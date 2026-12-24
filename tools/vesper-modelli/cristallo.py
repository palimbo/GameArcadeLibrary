# Ialina, the planet of crystal (the seventh world of Approdo su Vesper), modelled in Blender:
#   gspider  the glass spider: the sciamino's skeleton (body, head, six legs) in clear glass, with a glowing heart inside
#   gShard   one of the glass shards on its back (white: tinted by the game; they chip off one by one)
#   gmoth    the glass moth: a faceted body with feathery antennae (origin in the middle, facing +z)
#   gmothW   one of its wings, a pane of glass with lead veins (origin at the root, out along +x: the game mirrors it)
#   prism    the stand of a light prism: a stone drum with a ring of runes, a fork on top where the crystal turns
#   prismC   the crystal of the prism, lying along +z with a pointed lens at the front (white: tinted and lit by the game)
#   lens     a light well: a pillar with a big crystal lamp that throws a beam along +z
#   ctree    a crystal tree: a trunk of crystal columns that branches into a crown of shards
#   geode    a split geode: a rough stone shell, open on one side, crystals inside (white: rock; magenta: dark layers)
#   coT      the Colosso di Cristallo, the glass giant: the torso (origin at the hips, the hollow for the heart at the front)
#   coH      its head (origin at the neck)
#   coA      one arm, hanging from the shoulder (origin), with a crystal fist: the game mirrors it for the other side
#   coL      one leg, hanging from the hip (origin): the game mirrors it
#   coP      one armour plate of crystal (origin at its middle, facing +z; white: tinted by the game)
#   coC      its heart, a faceted gem (white: tinted and lit by the game)
#   b_damper  (camp) the resonance damper: a tuning fork on a drum that keeps the crystals quiet around it
#   b_clamp   (camp) the crystal lantern: a crystal in a cage of metal that turns the glow of the crystals into energy
# Usage: python3 cristallo.py [names...] [preview]   (no names = all of them)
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

def rigid(name, target, ao=0.4, prev=None, pfx='cr_'):
    """One rigid piece ("obj" bone), placed by the game as it is."""
    for o in OBJS: o["bone"] = "obj"
    if PREVIEW:
        apply_budget(target); p = prev or {}
        preview(D + pfx + name + '.png', views=p.get('views', ((0.6, 0.3), (2.6, 0.25))), dist=p.get('dist', 4), target=p.get('target', (0, 0.5, 0)), size=p.get('size', (420, 340)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})

def gem(name, a, b, r, m, seg=6, tip=0.35, base_tip=0.0, **kw):
    """A crystal: a prism with seg sides from a to b, pointed at b (tip: length of the point, as a share of the length)."""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; k = a + d * (1 - tip)
    o = cyl(name, tuple(a + d * base_tip), tuple(k), r, r * 0.92, m, seg=seg, **kw); smooth(o, 0)
    p = cyl(name + 'p', tuple(k), tuple(b), r * 0.92, 0.0, m, seg=seg, caps=False, **kw); smooth(p, 0)
    if base_tip > 0: smooth(cyl(name + 'q', tuple(a + d * base_tip), tuple(a), r, 0.0, m, seg=seg, caps=False, **kw), 0)
    return o

def glass_mats():
    return (mat('glA', '#a8ecff', emit=0.25, rough=0.05), mat('glB', '#d8c4ff', emit=0.25, rough=0.05), mat('glD', '#4a5a8a', rough=0.2),
            mat('glH', '#ff7ae0', emit=2.4), mat('glE', '#ffffff', emit=2.6), mat('glL', '#2a3050', rough=0.3))

# =====================================================================
# the glass spider, on the sciamino's skeleton
def gl_leg(name, M, bone, col, tip):
    """A long glass leg in the leg's own space: up to a high knee, down to a needle foot."""
    n0 = len(OBJS)
    gem(name + 'a', (0, 0, 0), (0.34, 0.34, 0), 0.05, col, seg=5, tip=0.12, bone=bone)
    gem(name + 'b', (0.32, 0.34, 0), (0.7, -0.42, 0), 0.04, col, seg=5, tip=0.3, bone=bone)
    smooth(ellipsoid(name + 'k', (0.33, 0.34, 0), (0.06, 0.06, 0.06), tip, seg=6, rings=4, bone=bone), 180)
    for o in OBJS[n0:]: place(o, M)
if want('gspider'):
    reset(); P = POSE['swarm']
    Mb, Mh = P[0]['M'], P[1]['M']
    A_, B_, D_, H_, E_, L_ = glass_mats()
    # the body: a faceted glass bulb with a glowing heart inside, a dark spine
    o = ellipsoid('ab', (0, 0.08, -0.22), (0.34, 0.26, 0.42), A_, seg=8, rings=5, bone='body'); smooth(o, 0)
    smooth(ellipsoid('heart', (0, 0.1, -0.2), (0.12, 0.12, 0.14), H_, seg=6, rings=4, bone='body'), 0)
    smooth(ellipsoid('th', (0, 0.02, 0.12), (0.24, 0.16, 0.22), B_, seg=8, rings=5, bone='body'), 0)
    smooth(box('spine', (0, 0.3, -0.2), (0.05, 0.05, 0.6), L_, bone='body'), 0)
    for o in OBJS: place(o, Mb)
    n0 = len(OBJS)
    # the head: a small cut gem with a crown of eyes and two glass fangs
    smooth(ellipsoid('hd', (0, 0.0, 0.0), (0.18, 0.13, 0.17), B_, seg=7, rings=4, bone='head'), 0)
    for k in range(4):
        a = (k - 1.5) * 0.45
        smooth(ellipsoid('eye%d' % k, (math.sin(a) * 0.14, 0.09, 0.1 + math.cos(a) * 0.03), (0.035, 0.035, 0.035), E_, seg=6, rings=4, bone='head'), 180)
    for s in (-1, 1): gem('fang%d' % s, (0.07 * s, -0.04, 0.13), (0.06 * s, -0.24, 0.24), 0.035, A_, seg=4, tip=0.6, bone='head')
    for o in OBJS[n0:]: place(o, Mh)
    legs = []
    for i in range(6):
        gl_leg('leg%d' % i, P[2 + i]['M'], 'leg%d' % i, A_ if i % 2 else B_, D_); legs.append('leg%d' % i)
    bones = [{"name": "body", "M": Mb, "seg": seg_of(Mb, (0, 0, 0.2), (0, 0, -0.6))}, {"name": "head", "M": Mh, "seg": seg_of(Mh, (0, 0, 0), (0, 0, 0.3))}]
    bones += [{"name": n, "M": P[2 + i]['M'], "seg": seg_of(P[2 + i]['M'], (0, 0, 0), (0.7, -0.4, 0))} for i, n in enumerate(legs)]
    if PREVIEW:
        apply_budget(1400); preview(D + 'cr_gspider.png', views=((0.6, 0.35), (2.4, 0.3), (0, 0.1)), dist=3.2, target=(0, 0.5, 0.1), size=(420, 340))
    else:
        export(D + 'gspider.json', {"bones": bones, "pairs": [], "blend": 0.06, "ao": 0.3, "target": 1400})
if want('gShard'):
    reset(); W_ = mat('gsW', '#ffffff', emit=0.5, rough=0.05); K_ = mat('gsK', '#b8c8ff', emit=0.3, rough=0.05)
    gem('s', (0, -0.05, 0), (0, 0.42, 0), 0.07, W_, seg=5, tip=0.4, base_tip=0.1)
    gem('t', (0.04, -0.02, 0.02), (0.12, 0.24, 0.05), 0.04, K_, seg=4, tip=0.45)
    rigid('gShard', 80, ao=0.1, prev={'dist': 1.4, 'target': (0, 0.2, 0)})

# =====================================================================
# the glass moth
if want('gmoth'):
    reset(); A_, B_, D_, H_, E_, L_ = glass_mats()
    smooth(ellipsoid('th', (0, 0, 0.15), (0.18, 0.16, 0.24), B_, seg=8, rings=5), 0)
    smooth(ellipsoid('ab', (0, -0.02, -0.32), (0.15, 0.13, 0.36), A_, seg=8, rings=5), 0)
    smooth(ellipsoid('core', (0, 0, -0.3), (0.07, 0.07, 0.2), H_, seg=6, rings=4), 0)
    smooth(ellipsoid('hd', (0, 0.02, 0.45), (0.12, 0.1, 0.1), B_, seg=7, rings=4), 0)
    for s in (-1, 1):
        smooth(ellipsoid('eye%d' % s, (0.08 * s, 0.05, 0.5), (0.05, 0.05, 0.05), E_, seg=6, rings=4), 180)
        smooth(tube('ant%d' % s, [(0.04 * s, 0.08, 0.52), (0.14 * s, 0.25, 0.7), (0.26 * s, 0.32, 0.8)], [0.015, 0.012, 0.01], L_, sides=4, sub=2), 180)
        for k in range(4): gem('fe%d%d' % (s, k), (0.08 * s + 0.045 * k * s, 0.17 + 0.04 * k, 0.6 + 0.05 * k), (0.12 * s + 0.045 * k * s, 0.3 + 0.03 * k, 0.6 + 0.05 * k), 0.012, A_, seg=3, tip=0.5)
    for k in range(3): smooth(torus('rg%d' % k, (0, -0.02, -0.15 - k * 0.18), 0.12 - k * 0.02, 0.015, L_, seg=8, rseg=3, axis='Z'), 0)
    rigid('gmoth', 500, ao=0.25, prev={'dist': 2.2, 'target': (0, 0, 0)})
if want('gmothW'):
    reset(); A_, B_, D_, H_, E_, L_ = glass_mats()
    import bmesh
    # a fore wing and a hind wing, panes of glass with lead veins between them
    def pane(name, pts, m, th=0.025):
        bm = bmesh.new(); top = [bm.verts.new((x, th, z)) for x, z in pts]; bot = [bm.verts.new((x, -th, z)) for x, z in pts]
        bm.faces.new(top); bm.faces.new(list(reversed(bot)))
        for i in range(len(pts)):
            j = (i + 1) % len(pts); bm.faces.new((top[i], bot[i], bot[j], top[j]))
        smooth(from_bm(name, bm, m), 0)
    pane('fw', [(0, 0.12), (0.5, 0.42), (1.05, 0.5), (1.3, 0.3), (1.1, 0.0), (0.5, -0.05), (0, -0.02)], B_)
    pane('hw', [(0, -0.05), (0.45, -0.1), (0.85, -0.35), (0.7, -0.62), (0.3, -0.55), (0, -0.25)], A_)
    for k, (x, z) in enumerate([(1.2, 0.35), (0.95, 0.48), (1.15, 0.05), (0.8, -0.45), (0.5, -0.55)]):
        smooth(tube('vn%d' % k, [(0, 0.035, 0), (x * 0.5, 0.035, z * 0.6), (x, 0.035, z)], [0.022, 0.018, 0.012], L_, sides=4, sub=2), 180)
    smooth(ellipsoid('spot', (0.85, 0.04, 0.28), (0.12, 0.02, 0.1), H_, seg=8, rings=3), 180)
    rigid('gmothW', 300, ao=0.15, prev={'dist': 2.6, 'target': (0.6, 0, 0)})

# =====================================================================
# the light prisms and the light wells
if want('prism'):
    reset(); S_ = mat('prS', '#6a6a8a', rough=0.7); K_ = mat('prK', '#3a3a5a', rough=0.6); R_ = mat('prR', '#9ae8ff', emit=1.4); M_ = mat('prM', '#8a8aa8', rough=0.4)
    o = lathe('drum', [(0.75, -0.3), (0.75, 0.15), (0.62, 0.3), (0.55, 0.7), (0.66, 0.85), (0.5, 0.95), (0.0, 0.95)], S_, seg=8); smooth(displace(o, 0.02, 0.3, 4), 30)
    keep(smooth(torus('ring', (0, 0.5, 0), 0.58, 0.04, K_, seg=8, rseg=3), 0))
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        smooth(box('rune%d' % k, (math.cos(a) * 0.6, 0.5, math.sin(a) * 0.6), (0.08, 0.14, 0.03), R_), 0); xform(OBJS[-1], rot=(0, -a + math.pi / 2, 0), pivot=(math.cos(a) * 0.6, 0.5, math.sin(a) * 0.6))
    smooth(cyl('axle', (0, 0.9, 0), (0, 1.05, 0), 0.18, 0.14, M_, seg=8), 30)
    for s in (-1, 1):
        smooth(box('fork%d' % s, (0.42 * s, 1.25, 0), (0.08, 0.5, 0.16), M_, bevel=0.02), 35)
        smooth(ellipsoid('pin%d' % s, (0.42 * s, 1.35, 0), (0.06, 0.06, 0.06), R_, seg=6, rings=4), 180)
    smooth(box('yoke', (0, 1.03, 0), (0.92, 0.08, 0.18), M_, bevel=0.02), 35)
    rigid('prism', 420, ao=0.4, prev={'dist': 4, 'target': (0, 0.7, 0)})
if want('prismC'):
    reset(); W_ = mat('pcW', '#ffffff', emit=0.6, rough=0.05); K_ = mat('pcK', '#c8d8ff', emit=0.3, rough=0.05); M_ = mat('pcM', '#5a5a7a', rough=0.4)
    # a long six-sided crystal lying along z, pointed at the front (where the light goes out), cut flat at the back
    gem('c', (0, 0, -0.45), (0, 0, 0.7), 0.24, W_, seg=6, tip=0.32)
    for s in (-1, 1): gem('s%d' % s, (0.12 * s, 0.1, -0.3), (0.2 * s, 0.22, 0.2), 0.08, K_, seg=5, tip=0.4)
    keep(smooth(torus('band', (0, 0, -0.05), 0.25, 0.035, M_, seg=6, rseg=3, axis='Z'), 0))
    for s in (-1, 1): smooth(cyl('ax%d' % s, (0.25 * s, 0, -0.05), (0.38 * s, 0, -0.05), 0.05, 0.05, M_, seg=6), 30)
    rigid('prismC', 220, ao=0.15, prev={'dist': 2.2, 'target': (0, 0, 0.1)})
if want('lens'):
    reset(); S_ = mat('lnS', '#6a6a8a', rough=0.7); K_ = mat('lnK', '#3a3a5a', rough=0.6); W_ = mat('lnW', '#fff4d0', emit=2.2, rough=0.05)
    A_ = mat('lnA', '#a8ecff', emit=0.4, rough=0.05); G_ = mat('lnG', '#ffd27a', emit=1.6)
    o = lathe('base', [(1.2, -0.3), (1.1, 0.2), (0.8, 0.45), (0.5, 0.6), (0.0, 0.62)], S_, seg=8); smooth(displace(o, 0.03, 0.4, 2), 30)
    smooth(cyl('pillar', (0, 0.5, 0), (0, 2.2, 0), 0.32, 0.26, S_, seg=6), 0)
    for k in range(3): keep(smooth(torus('b%d' % k, (0, 0.9 + k * 0.5, 0), 0.31 - k * 0.02, 0.04, K_, seg=6, rseg=3), 0))
    # the lamp: a ring of crystal claws around a glowing ball, the light goes out along +z
    smooth(ellipsoid('lamp', (0, 2.6, 0.05), (0.42, 0.42, 0.42), W_, seg=8, rings=6), 0)
    for k in range(6):
        a = k * math.pi / 3
        gem('cl%d' % k, (math.cos(a) * 0.25, 2.6 + math.sin(a) * 0.25, -0.35), (math.cos(a) * 0.5, 2.6 + math.sin(a) * 0.5, 0.45), 0.08, A_, seg=5, tip=0.35)
    smooth(cyl('snout', (0, 2.6, 0.3), (0, 2.6, 0.75), 0.22, 0.3, K_, seg=8, caps=False), 0)
    smooth(ellipsoid('eye', (0, 2.6, 0.72), (0.24, 0.24, 0.05), G_, seg=8, rings=4), 0)
    for k in range(5): gem('rk%d' % k, (math.cos(k * 1.26) * 0.9, 0, math.sin(k * 1.26) * 0.9), (math.cos(k * 1.26) * 1.2, 0.9 + (k % 2) * 0.3, math.sin(k * 1.26) * 1.2), 0.12, A_, seg=5, tip=0.4)
    rigid('lens', 700, ao=0.4, prev={'dist': 6, 'target': (0, 1.5, 0)})

# =====================================================================
# scenery
if want('ctree'):
    reset(); W_ = mat('ctW', '#ffffff', emit=0.15, rough=0.1); M_ = mat('ctM', '#ff00ff', emit=0.5, rough=0.1); K_ = mat('ctK', '#3a3a5a', rough=0.5)
    # a trunk of three leaning crystal columns (white: the game's crystal colour), a crown of shards (magenta: the second colour)
    for k in range(3):
        a = k * 2.094
        gem('tr%d' % k, (math.cos(a) * 0.25, -0.3, math.sin(a) * 0.25), (math.cos(a) * 0.12, 3.2, math.sin(a) * 0.12), 0.16, W_, seg=6, tip=0.1)
    for k in range(7):
        a = k * 0.9; h = 2.6 + (k % 3) * 0.4; l = 1.2 + (k % 2) * 0.5
        gem('br%d' % k, (0, h, 0), (math.cos(a) * l, h + 0.9 + (k % 2) * 0.4, math.sin(a) * l), 0.1, W_, seg=5, tip=0.3)
        gem('lf%d' % k, (math.cos(a) * l * 0.9, h + 0.8, math.sin(a) * l * 0.9), (math.cos(a) * l * 1.2, h + 1.8, math.sin(a) * l * 1.2), 0.2, M_, seg=5, tip=0.45, base_tip=0.15)
    gem('top', (0, 3.0, 0), (0, 5.0, 0), 0.28, M_, seg=6, tip=0.4)
    for k in range(4): smooth(ellipsoid('rt%d' % k, (math.cos(k * 1.57 + 0.4) * 0.5, -0.05, math.sin(k * 1.57 + 0.4) * 0.5), (0.3, 0.15, 0.2), K_, seg=6, rings=3), 0)
    rigid('ctree', 520, ao=0.4, prev={'dist': 9, 'target': (0, 2.5, 0)})
if want('geode'):
    reset(); W_ = mat('geW', '#ffffff', rough=0.85); M_ = mat('geM', '#ff00ff', rough=0.85); C_ = mat('geC', '#c8a0ff', emit=0.9, rough=0.05); A_ = mat('geA', '#9ae8ff', emit=0.7, rough=0.05)
    import bmesh
    # a stone shell: a sphere with the front (+z) cut open, the inside lined with a dark band and crystals pointing inwards
    o = ellipsoid('shell', (0, 0.8, 0), (1.5, 1.25, 1.4), W_, seg=14, rings=9)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > 0.6], context='FACES')
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.25)
    bm.to_mesh(o.data); bm.free(); smooth(displace(o, 0.08, 0.5, 3), 40)
    keep(smooth(torus('lip', (0, 0.8, 0.6), 1.3, 0.1, M_, seg=14, rseg=3, axis='Z'), 0))
    for k in range(12):
        a = k * 0.53; r = 1.05
        c = (math.cos(a) * r * 0.9, 0.8 + math.sin(a) * r * 0.75, -0.3 + (k % 3) * 0.25)
        gem('c%d' % k, c, (c[0] * 0.45, 0.8 + (c[1] - 0.8) * 0.45, c[2] + 0.35), 0.12 + (k % 2) * 0.04, C_ if k % 2 else A_, seg=5, tip=0.4)
    rigid('geode', 700, ao=0.5, prev={'dist': 6, 'target': (0, 0.8, 0)})

# =====================================================================
# the Colosso di Cristallo, the glass giant
def co_mats():
    return (mat('coA', '#8ad8f0', emit=0.2, rough=0.08), mat('coB', '#b8a0f0', emit=0.2, rough=0.08), mat('coS', '#4a4a6a', rough=0.6),
            mat('coK', '#2a2a44', rough=0.5), mat('coE', '#ffffff', emit=3.0), mat('coG', '#ff7ae0', emit=1.4))
if want('coT'):
    reset(); A_, B_, S_, K_, E_, G_ = co_mats()
    # a pelvis of stone, a waist, a broad chest of crystal blocks around a hollow at the front where the heart sits
    smooth(displace(ellipsoid('pelvis', (0, 0.1, 0), (0.95, 0.5, 0.7), S_, seg=8, rings=5), 0.04, 0.4, 2), 0)
    smooth(cyl('waist', (0, 0.3, 0), (0, 1.1, 0), 0.55, 0.75, K_, seg=7), 0)
    for k, (x, y, z, sx, sy, sz, m) in enumerate([(0, 1.9, -0.25, 1.35, 0.9, 0.55, A_), (-0.7, 1.6, 0.15, 0.6, 0.8, 0.5, B_), (0.7, 1.6, 0.15, 0.6, 0.8, 0.5, B_),
                                                  (-0.55, 2.35, 0.2, 0.65, 0.4, 0.45, A_), (0.55, 2.35, 0.2, 0.65, 0.4, 0.45, A_), (0, 1.05, 0.25, 0.55, 0.35, 0.35, B_)]):
        smooth(displace(ellipsoid('blk%d' % k, (x, y, z), (sx, sy, sz), m, seg=7, rings=4), 0.03, 0.3, k), 0)
    keep(smooth(torus('socket', (0, 1.55, 0.6), 0.36, 0.07, K_, seg=8, rseg=3, axis='Z'), 0))
    for s in (-1, 1):
        smooth(ellipsoid('sh%d' % s, (1.45 * s, 2.3, -0.05), (0.5, 0.45, 0.5), S_, seg=7, rings=4), 0)
        for k in range(3): gem('sp%d%d' % (s, k), (1.4 * s, 2.5, -0.3 + k * 0.25), (1.9 * s + 0.1 * k * s, 3.4 - k * 0.2, -0.5 + k * 0.3), 0.14, A_ if k % 2 else B_, seg=5, tip=0.4)
    for k in range(5): gem('back%d' % k, (-0.6 + k * 0.3, 2.0 + (k % 2) * 0.3, -0.6), (-0.8 + k * 0.4, 3.0 + (k % 2) * 0.4, -1.3), 0.16, B_ if k % 2 else A_, seg=5, tip=0.4)
    for k in range(4): smooth(box('vein%d' % k, (0, 1.2 + k * 0.35, 0.68), (0.9 - k * 0.1, 0.05, 0.05), G_), 0)
    rigid('coT', 1100, ao=0.5, prev={'dist': 8, 'target': (0, 1.3, 0)})
if want('coH'):
    reset(); A_, B_, S_, K_, E_, G_ = co_mats()
    smooth(displace(ellipsoid('skull', (0, 0.45, 0.05), (0.5, 0.45, 0.5), S_, seg=8, rings=5), 0.03, 0.3, 4), 0)
    smooth(box('brow', (0, 0.6, 0.42), (0.85, 0.16, 0.2), K_, bevel=0.03), 0)
    for s in (-1, 1): smooth(ellipsoid('eye%d' % s, (0.2 * s, 0.48, 0.5), (0.09, 0.06, 0.05), E_, seg=6, rings=4), 0)
    smooth(box('jaw', (0, 0.18, 0.3), (0.6, 0.18, 0.4), K_, bevel=0.03), 0)
    for k in range(5): gem('cr%d' % k, ((k - 2) * 0.18, 0.75, -0.05), ((k - 2) * 0.3, 1.4 - abs(k - 2) * 0.18, -0.25), 0.1, A_ if k % 2 else B_, seg=5, tip=0.4)
    rigid('coH', 500, ao=0.4, prev={'dist': 3.2, 'target': (0, 0.5, 0)})
if want('coA'):
    reset(); A_, B_, S_, K_, E_, G_ = co_mats()
    # out to the +x side: a stone shoulder ball, an upper arm and a forearm of crystal, a heavy fist of crystal blocks
    smooth(ellipsoid('ball', (0.15, 0, 0), (0.42, 0.42, 0.42), S_, seg=7, rings=4), 0)
    gem('up', (0.25, 0.0, 0), (0.45, -1.5, 0.05), 0.3, A_, seg=6, tip=0.05, base_tip=0.05)
    smooth(ellipsoid('elb', (0.45, -1.5, 0.05), (0.3, 0.3, 0.3), K_, seg=6, rings=4), 0)
    gem('fo', (0.45, -1.5, 0.05), (0.5, -2.8, 0.25), 0.34, B_, seg=6, tip=0.05, base_tip=0.05)
    smooth(displace(ellipsoid('fist', (0.5, -3.15, 0.3), (0.55, 0.5, 0.55), A_, seg=7, rings=5), 0.04, 0.3, 7), 0)
    for k in range(4): gem('kn%d' % k, (0.25 + k * 0.17, -3.3, 0.55), (0.2 + k * 0.2, -3.6, 0.85), 0.09, B_, seg=4, tip=0.5)
    for k in range(3): gem('el%d' % k, (0.45, -1.4 - k * 0.1, -0.2), (0.6 + k * 0.1, -1.1 - k * 0.2, -0.75), 0.1, B_, seg=5, tip=0.5)
    smooth(box('vein', (0.48, -2.2, 0.38), (0.06, 0.9, 0.05), G_), 0)
    rigid('coA', 700, ao=0.4, prev={'dist': 6, 'target': (0.4, -1.6, 0)})
if want('coL'):
    reset(); A_, B_, S_, K_, E_, G_ = co_mats()
    smooth(ellipsoid('hip', (0, 0, 0), (0.4, 0.4, 0.4), S_, seg=7, rings=4), 0)
    gem('th', (0.05, 0, 0), (0.12, -1.3, 0.1), 0.38, B_, seg=6, tip=0.05, base_tip=0.05)
    smooth(ellipsoid('kn', (0.12, -1.3, 0.12), (0.34, 0.32, 0.34), K_, seg=6, rings=4), 0)
    gem('sh', (0.12, -1.3, 0.1), (0.12, -2.4, 0.0), 0.34, A_, seg=6, tip=0.05, base_tip=0.05)
    smooth(displace(box('foot', (0.12, -2.45, 0.25), (0.8, 0.35, 1.1), S_, bevel=0.06), 0.03, 0.3, 2), 0)
    for k in range(3): gem('toe%d' % k, (-0.15 + k * 0.27, -2.55, 0.65), (-0.2 + k * 0.32, -2.55, 1.05), 0.1, A_, seg=4, tip=0.5)
    gem('kc', (0.12, -1.2, 0.3), (0.15, -0.9, 0.8), 0.12, A_, seg=5, tip=0.5)
    rigid('coL', 500, ao=0.4, prev={'dist': 6, 'target': (0, -1.2, 0)})
if want('coP'):
    reset(); W_ = mat('cpW', '#ffffff', emit=0.35, rough=0.05); M_ = mat('cpM', '#5a5a7a', rough=0.4)
    # a slab of crystal blocks, pointing outwards (+z), held by a dark rim
    smooth(displace(box('slab', (0, 0, 0), (0.9, 0.8, 0.16), M_, bevel=0.04), 0.02, 0.3, 3), 0)
    for k, (x, y, l) in enumerate([(-0.25, 0.2, 0.5), (0.2, 0.25, 0.65), (0.0, -0.18, 0.55), (-0.3, -0.25, 0.35), (0.3, -0.2, 0.4)]):
        gem('g%d' % k, (x, y, 0.0), (x * 1.3, y * 1.3, l), 0.17, W_, seg=5, tip=0.45)
    rigid('coP', 220, ao=0.3, prev={'dist': 2.6, 'target': (0, 0, 0.2)})
if want('coC'):
    reset(); W_ = mat('ccW', '#ffffff', emit=1.4, rough=0.05)
    gem('a', (0, -0.4, 0), (0, 0.4, 0), 0.32, W_, seg=8, tip=0.4, base_tip=0.4)
    rigid('coC', 80, ao=0.1, prev={'dist': 2, 'target': (0, 0, 0)})

# =====================================================================
# the camp: resonance damper and crystal lantern (same style as the base: white panels, orange stripes, cyan lights)
def bmats():
    return (mat('hull', '#d8dee8', rough=0.4), mat('stripe', '#ff8a3a', rough=0.45), mat('dark', '#3a4250'), mat('metal', '#5a6676', rough=0.35),
            mat('cyan', '#7ef0d8', emit=1.3), mat('crys', '#c8a0ff', emit=1.2, rough=0.05))
def finish(name, target, ao=0.4, prev=None):
    """A piece of the camp (same rules as base.py)."""
    for o in OBJS: o["bone"] = "obj"
    if PREVIEW:
        apply_budget(target); p = prev or {}
        preview(D + 'base_' + name + '.png', views=p.get('views', ((0.6, 0.35), (2.6, 0.3))), dist=p.get('dist', 5), target=p.get('target', (0, 0.8, 0)), size=p.get('size', (420, 340)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})
if want('b_damper'):
    reset(); H_, S_, K_, M_, C_, R_ = bmats()
    smooth(cyl('drum', (0, 0, 0), (0, 0.6, 0), 0.6, 0.55, H_, seg=10), 35)
    keep(smooth(torus('str', (0, 0.3, 0), 0.6, 0.05, S_, seg=10, rseg=3), 0))
    smooth(cyl('stem', (0, 0.6, 0), (0, 1.3, 0), 0.1, 0.08, M_, seg=8), 40)
    # the tuning fork: two prongs, and a soft blue ring between them that hums
    smooth(box('u', (0, 1.35, 0), (0.62, 0.12, 0.14), M_, bevel=0.02), 35)
    for s in (-1, 1): smooth(box('pr%d' % s, (0.27 * s, 2.0, 0), (0.09, 1.3, 0.12), M_, bevel=0.02), 35)
    for k in range(3): keep(smooth(torus('hum%d' % k, (0, 1.6 + k * 0.35, 0), 0.16, 0.025, C_, seg=8, rseg=3, axis='X'), 0))
    for k in range(4): smooth(box('ft%d' % k, (math.cos(k * 1.57) * 0.62, 0.08, math.sin(k * 1.57) * 0.62), (0.2, 0.16, 0.2), K_), 0)
    smooth(ellipsoid('led', (0, 0.45, 0.56), (0.06, 0.06, 0.02), C_, seg=6, rings=4), 180)
    finish('b_damper', 280, ao=0.35, prev={'dist': 5, 'target': (0, 1.2, 0)})
if want('b_clamp'):
    reset(); H_, S_, K_, M_, C_, R_ = bmats()
    smooth(box('base', (0, 0.2, 0), (0.9, 0.4, 0.9), H_, bevel=0.05), 35)
    smooth(box('str', (0, 0.25, 0.46), (0.7, 0.07, 0.02), S_), 0)
    # a cage of four bars around a big crystal, a cap on top with a little dish
    for k in range(4):
        a = k * 1.57 + 0.785
        smooth(cyl('bar%d' % k, (math.cos(a) * 0.38, 0.4, math.sin(a) * 0.38), (math.cos(a) * 0.32, 1.75, math.sin(a) * 0.32), 0.04, 0.035, M_, seg=5), 40)
    gem('cry', (0, 0.4, 0), (0, 1.7, 0), 0.24, R_, seg=6, tip=0.3, base_tip=0.15)
    smooth(cyl('cap', (0, 1.75, 0), (0, 1.9, 0), 0.48, 0.38, K_, seg=8), 35)
    smooth(ellipsoid('led', (0.3, 0.3, 0.46), (0.05, 0.05, 0.02), C_, seg=6, rings=4), 180)
    smooth(cyl('cable', (0.46, 0.15, 0), (0.8, 0.02, 0.3), 0.03, 0.03, K_, seg=4), 0)
    finish('b_clamp', 260, ao=0.35, prev={'dist': 4.5, 'target': (0, 1.0, 0)})
