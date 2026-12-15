# The animations of Approdo su Vesper, made in Blender: an armature for each character with the same
# joints the game moves, keyframed actions (walk, run, dodge, jump, landing...), sampled and packed for the game.
# The game plays these clips and blends them (idle, walk and run by speed; air, landing, dodge, hurt and death
# on top); only the aim of the arms and the recoil stay computed by the game, layered over the clips.
#
# Usage:  python3 animazioni.py            export .prove/vesper-modelli/animazioni.json (all characters)
#         python3 animazioni.py preview    also render contact sheets of every clip (Cycles) in .prove/vesper-modelli/
import sys, json, math, os
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
OUT = os.path.join(QUI, '..', '..', '.prove', 'vesper-modelli') + os.sep
os.makedirs(OUT, exist_ok=True)
import bpy
from mathutils import Matrix, Vector

PREVIEW = 'preview' in sys.argv
ONLY = [a for a in sys.argv[1:] if a != 'preview']

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------------------------------------
# A character: bones with parent, offset from the parent (at rest every bone is only translated,
# as in the game's code), the channels the clips drive, and which mesh bone each one moves.
#   channels: 'rx','ry','rz' rotations (applied as the game does: m * Ry * Rx * Rz), 'tx','ty','tz' offsets
# ---------------------------------------------------------------------------------------------
class Char:
    def __init__(self, name, bones, opts=None, view=None):
        # bones: [(bone, parent, offset, channels, mesh_bone or None)]
        # opts: {bone: {'ry0': rest yaw, 'sc': (sx, sy, sz) scale the game applies before the rotations}}
        #   a negative sx is the game's mirror of a left leg: there Blender turns the other way round (ry, rz negated)
        self.name = name; self.bones = bones; self.opts = opts or {}; self.view = view or {}
        self.channels = [(b, c) for b, _, _, chs, _ in bones for c in chs]
        self.clips = {}
    def chan_names(self): return ['%s.%s' % bc for bc in self.channels]

def astro_char():
    B = []
    B.append(('root', None, (0, 0, 0), ['rx', 'ty'], None))
    B.append(('hips', 'root', (0, 0.98, 0), ['ty', 'rx', 'ry', 'rz'], 'pelvis'))
    for s, side in ((-1, 'L'), (1, 'R')):
        B.append(('thigh' + side, 'hips', (s * 0.14, -0.04, 0), ['rx', 'rz'], 'thigh' + side))
        B.append(('shin' + side, 'thigh' + side, (0, -0.42, 0), ['rx'], 'shin' + side))
    B.append(('torso', 'hips', (0, 0.1, 0), ['rx', 'ry', 'rz'], 'torso'))
    B.append(('pack', 'torso', (0, 0.06, -0.29), ['rx'], 'pack'))
    B.append(('head', 'torso', (0, 0.6, 0.02), ['rx', 'ry'], 'head'))
    for s, side in ((-1, 'L'), (1, 'R')):
        B.append(('upper' + side, 'torso', (s * 0.37, 0.52, 0), ['rx', 'rz'], 'upper' + side))
        B.append(('fore' + side, 'upper' + side, (0, -0.34, 0), ['rx'], 'fore' + side))
    return Char('astro', B)

# ---------------------------------------------------------------------------------------------
# Blender side: armature, actions with keyframes, sampling
# ---------------------------------------------------------------------------------------------
def build_armature(ch):
    arm = bpy.data.armatures.new(ch.name); ob = bpy.data.objects.new(ch.name, arm)
    bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    world = {}
    for b, par, off, chs, _ in ch.bones:
        p = (world[par] if par else Vector((0, 0, 0))) + Vector(off); world[b] = p
        eb = arm.edit_bones.new(b)
        ry0 = ch.opts.get(b, {}).get('ry0', 0.0)
        eb.matrix = Matrix.Translation(p) @ Matrix.Rotation(ry0, 4, 'Y'); eb.length = 0.12   # bone axes = game axes (Y up)
        if par: eb.parent = arm.edit_bones[par]; eb.use_connect = False
    bpy.ops.object.mode_set(mode='POSE')
    for pb in ob.pose.bones:
        pb.rotation_mode = 'ZXY'   # R = Ry * Rx * Rz, the game's order
        sc = ch.opts.get(pb.name, {}).get('sc')
        if sc: pb.scale = sc
    ch.world = world
    return ob

def set_channel(pb, c, v, ch=None):
    sc = ch.opts.get(pb.name, {}).get('sc') if ch else None
    if sc and sc[0] < 0 and c in ('ry', 'rz'): v = -v   # mirrored bone
    if c[0] == 'r': pb.rotation_euler['xyz'.index(c[1])] = v
    else: pb.location['xyz'.index(c[1])] = v

def make_action(ob, ch, clip):
    """clip = {'fps', 'len' (frames), 'loop', 'keys': {frame: {channel: value}}, 'base': {channel: value}}"""
    act = bpy.data.actions.new(ch.name + '_' + clip['name'])
    ob.animation_data_create(); ob.animation_data.action = act
    keys = clip['keys']; frames = sorted(keys)
    if clip['loop'] and clip['len'] not in keys: keys[clip['len']] = keys[frames[0]]; frames.append(clip['len'])
    # every channel gets a value at every key frame: what the key says, else the last value it had (or the base)
    cur = {cn: clip['base'].get(cn, 0.0) for cn in ch.chan_names()}
    for f in frames:
        for cn, v in keys[f].items():
            assert cn in cur, (clip['name'], cn)
            cur[cn] = v
        for (b, c) in ch.channels:
            pb = ob.pose.bones[b]; set_channel(pb, c, cur['%s.%s' % (b, c)], ch)
            path = 'rotation_euler' if c[0] == 'r' else 'location'
            pb.keyframe_insert(path, index='xyz'.index(c[1]), frame=f + 1)
    return act

def sample(ob, ch, clip):
    """Values of every channel at every frame (the curves Blender interpolates between the keys)."""
    n = clip['len'] if clip['loop'] else clip['len'] + 1
    sc = bpy.context.scene; rows = []
    for f in range(n):
        sc.frame_set(f + 1)
        row = []
        for (b, c) in ch.channels:
            pb = ob.pose.bones[b]
            v = pb.rotation_euler['xyz'.index(c[1])] if c[0] == 'r' else pb.location['xyz'.index(c[1])]
            bsc = ch.opts.get(b, {}).get('sc')
            if bsc and bsc[0] < 0 and c in ('ry', 'rz'): v = -v
            row.append(v)
        rows.append(row)
    return rows

# ---------------------------------------------------------------------------------------------
# Preview: the exported character mesh skinned to the armature, rendered with Workbench
# ---------------------------------------------------------------------------------------------
def skin_mesh(ob, ch, rigname, extra=()):
    r = json.load(open(OUT + rigname + '.json'))
    names = r['bones']; meshbone = {mb: b for b, _, _, _, mb in ch.bones if mb}
    import bmesh
    verts, groups, cols = [], [], []
    rest = {b.name: b.matrix_local for b in ob.data.bones}
    for v in r['v']:
        b0, b1 = names[v['b'][0]], names[v['b'][1]]
        p0 = rest[meshbone[b0]] @ Vector(v['p0']); p1 = rest[meshbone[b1]] @ Vector(v['p1'])
        w = v['w']; verts.append(p0 * w + p1 * (1 - w)); groups.append(((meshbone[b0], w), (meshbone[b1], 1 - w)))
        c = r['pal'][v['c']]; a = v['ao']; cols.append((c[0] * a, c[1] * a, c[2] * a, 1))
    faces = [tuple(t) for t in r['t']]
    for name, bone in extra:   # rigid pieces carried by one bone (visor, blaster)
        e = json.load(open(OUT + name + '.json')); base = len(verts)
        M = Matrix([e['bones'][0]['M'][0:4], e['bones'][0]['M'][4:8], e['bones'][0]['M'][8:12], e['bones'][0]['M'][12:16]]).transposed() if 'M' in e['bones'][0] else None
        for v in e['v']:
            p = Vector(v['p0']); p = (ch.rest_of(name) @ p) if hasattr(ch, 'rest_of') else ch.world[bone] + p
            verts.append(p); groups.append(((bone, 1.0), (bone, 0.0)))
            c = e['pal'][v['c']]; cols.append((c[0], c[1], c[2], 1))
        faces += [tuple(base + i for i in t) for t in e['t']]
    me = bpy.data.meshes.new(rigname); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(rigname, me); bpy.context.scene.collection.objects.link(o)
    ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(cols): ca.data[i].color = c
    vg = {b: o.vertex_groups.new(name=b) for b, _, _, _, _ in ch.bones}
    for i, g in enumerate(groups):
        for b, w in g:
            if w > 0.001: vg[b].add([i], w, 'ADD')
    md = o.modifiers.new('arm', 'ARMATURE'); md.object = ob
    m = bpy.data.materials.new('vcol'); m.use_nodes = True; nt = m.node_tree
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    nt.links.new(at.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6
    me.materials.append(m)
    for pl in me.polygons: pl.use_smooth = True
    return o

def render_sheet(ob, ch, clip, path, frames=8, size=(220, 300), dist=4.2, target=(0, 1.0, 0), yaw=0.9):
    sc = bpy.context.scene
    # Cycles on the CPU (no graphics card here), few samples: enough to judge the poses
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
    if 'sun' not in bpy.data.objects:
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3.0; lo = bpy.data.objects.new('sun', l); sc.collection.objects.link(lo)
        lo.rotation_euler = (math.radians(-50), math.radians(-30), 0)
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.film_transparent = False
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.22, 0.28, 1)
    if 'cam' not in bpy.data.objects:
        cam = bpy.data.cameras.new('cam'); cam.angle = 0.6; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    co = bpy.data.objects['cam']; tgt = Vector(target)
    eye = tgt + Vector((math.sin(yaw) * math.cos(0.15), math.sin(0.15), math.cos(yaw) * math.cos(0.15))) * dist
    f = (tgt - eye).normalized(); up = Vector((0, 1, 0)); r = f.cross(up).normalized(); u = r.cross(f)
    co.matrix_world = Matrix.Translation(eye) @ Matrix((r, u, -f)).transposed().to_4x4()
    from PIL import Image
    n = clip['len']; picks = [round(i * (n if clip['loop'] else n) / (frames - (0 if clip['loop'] else 1))) for i in range(frames)]
    sheet = Image.new('RGB', (size[0] * frames, size[1]))
    for i, fr in enumerate(picks):
        sc.frame_set(fr + 1); fn = OUT + '_anim_tmp.png'; sc.render.filepath = fn
        bpy.ops.render.render(write_still=True)
        sheet.paste(Image.open(fn).convert('RGB'), (i * size[0], 0))
    sheet.save(path, quality=85)

# ---------------------------------------------------------------------------------------------
# The clips of the astronaut. Frames at 24 per second; walk and run are one full cycle (left and right step),
# played by the game in step with how far the astronaut has walked, so the feet do not slide.
# Signs as in the game: thigh/upper arm rx < 0 = forward, shin rx > 0 = knee bent, torso rx > 0 = leaning forward,
# arm rz: left < 0 and right > 0 = away from the body.
# ---------------------------------------------------------------------------------------------
REST = {'hips.rx': 0.0, 'shinL.rx': 0.05, 'shinR.rx': 0.05, 'upperL.rz': -0.12, 'upperR.rz': 0.12, 'foreL.rx': -0.12, 'foreR.rx': -0.12}

def mirror_cycle(right, n):
    """Keys of one side of a cycle, mirrored half a cycle later on the other side."""
    keys = {}
    for f, d in right.items():
        for cn, v in d.items():
            keys.setdefault(f % n, {})[cn] = v
            o = cn.replace('R.', '#.').replace('L.', 'R.').replace('#.', 'L.')
            # the other side half a cycle later; a middle channel (hips, torso...) repeats, mirrored, too
            ov = -v if (cn.endswith('.rz') or cn.endswith('.ry')) else v
            keys.setdefault((f + n // 2) % n, {})[o] = ov
    return keys

def astro_clips():
    C = []
    # ---- idle: breathing, a slow look around, weight shifting ----
    C.append({'name': 'idle', 'fps': 24, 'len': 96, 'loop': True, 'base': dict(REST), 'keys': {
        0: {'torso.rx': 0.0, 'hips.ty': 0.0, 'head.ry': 0.0, 'head.rx': 0.0, 'upperL.rz': -0.12, 'upperR.rz': 0.12, 'hips.rz': 0.0, 'pack.rx': 0.0},
        24: {'torso.rx': 0.035, 'hips.ty': -0.008, 'head.ry': 0.18, 'head.rx': 0.04, 'upperL.rz': -0.16, 'upperR.rz': 0.16, 'hips.rz': 0.02, 'pack.rx': 0.01},
        48: {'torso.rx': 0.0, 'hips.ty': 0.0, 'head.ry': 0.05, 'head.rx': -0.02, 'upperL.rz': -0.12, 'upperR.rz': 0.12, 'hips.rz': 0.0, 'pack.rx': -0.01},
        72: {'torso.rx': 0.035, 'hips.ty': -0.008, 'head.ry': -0.2, 'head.rx': 0.03, 'upperL.rz': -0.16, 'upperR.rz': 0.16, 'hips.rz': -0.02, 'pack.rx': 0.01},
    }})
    # ---- walk: contact, down, passing, up (right foot in front at frame 6, the left at 18) ----
    n = 24
    right = {
        6: {'thighR.rx': -0.45, 'shinR.rx': 0.06, 'upperR.rx': 0.42, 'foreR.rx': -0.15, 'hips.ry': -0.09, 'torso.ry': 0.12, 'hips.ty': -0.025, 'hips.rz': 0.0, 'pack.rx': 0.03},
        9: {'thighR.rx': -0.3, 'shinR.rx': 0.28, 'hips.ty': -0.05, 'hips.rz': 0.045, 'head.rx': 0.03},
        12: {'thighR.rx': -0.02, 'shinR.rx': 0.12, 'upperR.rx': 0.0, 'foreR.rx': -0.25, 'hips.ry': 0.0, 'torso.ry': 0.0, 'hips.ty': 0.025, 'hips.rz': 0.02, 'pack.rx': -0.02, 'head.rx': -0.02},
        15: {'thighR.rx': 0.22, 'shinR.rx': 0.1, 'hips.ty': 0.01},
        18: {'thighR.rx': 0.4, 'shinR.rx': 0.35, 'upperR.rx': -0.42, 'foreR.rx': -0.45},
        21: {'thighR.rx': 0.12, 'shinR.rx': 1.0},
        0: {'thighR.rx': -0.22, 'shinR.rx': 0.95},
        3: {'thighR.rx': -0.48, 'shinR.rx': 0.42},
    }
    keys = mirror_cycle(right, n)
    for f in keys: keys[f].setdefault('hips.rx', 0.08); keys[f].setdefault('torso.rx', 0.03)
    C.append({'name': 'walk', 'fps': 24, 'len': n, 'loop': True, 'base': dict(REST), 'keys': keys})
    # ---- run: longer strides, a moment in the air, bent arms pumping, leaning forward ----
    right = {
        6: {'thighR.rx': -0.75, 'shinR.rx': 0.2, 'upperR.rx': 0.7, 'foreR.rx': -1.0, 'hips.ry': -0.14, 'torso.ry': 0.18, 'hips.ty': -0.04, 'pack.rx': 0.05, 'head.rx': -0.05},
        8: {'thighR.rx': -0.5, 'shinR.rx': 0.5, 'hips.ty': -0.09, 'hips.rz': 0.05},
        11: {'thighR.rx': -0.05, 'shinR.rx': 0.3, 'hips.ty': -0.02, 'hips.rz': 0.0, 'upperR.rx': 0.1},
        14: {'thighR.rx': 0.45, 'shinR.rx': 0.25, 'hips.ty': 0.05, 'pack.rx': -0.04, 'head.rx': 0.0},
        17: {'thighR.rx': 0.6, 'shinR.rx': 1.1, 'upperR.rx': -0.65, 'foreR.rx': -1.3},
        21: {'thighR.rx': -0.1, 'shinR.rx': 1.75},
        2: {'thighR.rx': -0.7, 'shinR.rx': 1.2},
        4: {'thighR.rx': -0.85, 'shinR.rx': 0.5},
    }
    keys = mirror_cycle(right, n)
    for f in keys: keys[f].setdefault('hips.rx', 0.22); keys[f].setdefault('torso.rx', 0.12)
    C.append({'name': 'run', 'fps': 24, 'len': n, 'loop': True, 'base': dict(REST, **{'foreL.rx': -1.0, 'foreR.rx': -1.0}), 'keys': keys})
    # ---- dodge: a quick crouch, tucked and pitched forward in the air (the game turns the body at the feet: a small angle), legs out to land ----
    C.append({'name': 'dodge', 'fps': 24, 'len': 9, 'loop': False, 'base': dict(REST), 'keys': {
        0: {'root.rx': 0.0, 'hips.ty': -0.12, 'thighL.rx': -0.5, 'thighR.rx': -0.5, 'shinL.rx': 0.9, 'shinR.rx': 0.9, 'torso.rx': 0.35, 'upperL.rx': -0.6, 'upperR.rx': -0.6, 'foreL.rx': -0.8, 'foreR.rx': -0.8, 'head.rx': 0.2},
        3: {'root.rx': 0.4, 'hips.ty': 0.06, 'thighL.rx': -1.2, 'thighR.rx': -1.1, 'shinL.rx': 1.8, 'shinR.rx': 1.7, 'torso.rx': 0.6, 'upperL.rx': -1.0, 'upperR.rx': -0.9, 'foreL.rx': -1.4, 'foreR.rx': -1.4, 'head.rx': 0.35},
        6: {'root.rx': 0.45, 'thighL.rx': -0.9, 'thighR.rx': -0.8, 'shinL.rx': 1.3, 'shinR.rx': 1.2, 'torso.rx': 0.45},
        9: {'root.rx': 0.1, 'hips.ty': -0.05, 'thighL.rx': -0.45, 'thighR.rx': -0.3, 'shinL.rx': 0.6, 'shinR.rx': 0.5, 'torso.rx': 0.2, 'upperL.rx': -0.3, 'upperR.rx': -0.2, 'foreL.rx': -0.5, 'foreR.rx': -0.5, 'head.rx': 0.05},
    }})
    # ---- jump: crouch, push off with the arms swinging up (the dodge hop and jumps off a ledge) ----
    C.append({'name': 'jump', 'fps': 24, 'len': 8, 'loop': False, 'base': dict(REST), 'keys': {
        0: {'hips.ty': -0.14, 'thighL.rx': -0.55, 'thighR.rx': -0.55, 'shinL.rx': 1.0, 'shinR.rx': 1.0, 'torso.rx': 0.3, 'upperL.rx': 0.5, 'upperR.rx': 0.5, 'foreL.rx': -0.3, 'foreR.rx': -0.3},
        3: {'hips.ty': 0.04, 'thighL.rx': 0.1, 'thighR.rx': 0.05, 'shinL.rx': 0.15, 'shinR.rx': 0.1, 'torso.rx': -0.05, 'upperL.rx': -0.9, 'upperR.rx': -0.9, 'foreL.rx': -0.4, 'foreR.rx': -0.4},
        8: {'hips.ty': -0.03, 'thighL.rx': 0.2, 'thighR.rx': -0.55, 'shinL.rx': 0.9, 'shinR.rx': 0.85, 'torso.rx': 0.05, 'upperL.rx': -0.3, 'upperR.rx': -0.3, 'upperL.rz': -0.6, 'upperR.rz': 0.6},
    }})
    # ---- air: falling, one knee up, arms out for balance, a little flutter ----
    C.append({'name': 'air', 'fps': 24, 'len': 16, 'loop': True, 'base': dict(REST), 'keys': {
        0: {'hips.ty': -0.03, 'thighL.rx': 0.2, 'thighR.rx': -0.55, 'shinL.rx': 0.9, 'shinR.rx': 0.85, 'torso.rx': 0.05, 'upperL.rx': -0.3, 'upperR.rx': -0.3, 'upperL.rz': -0.6, 'upperR.rz': 0.6, 'foreL.rx': -0.35, 'foreR.rx': -0.35, 'pack.rx': -0.04},
        8: {'thighL.rx': 0.1, 'thighR.rx': -0.45, 'upperL.rz': -0.75, 'upperR.rz': 0.7, 'upperL.rx': -0.2, 'upperR.rx': -0.4, 'pack.rx': 0.02},
    }})
    # ---- land: the knees take the impact, a deep crouch, arms out, then standing up again ----
    C.append({'name': 'land', 'fps': 24, 'len': 12, 'loop': False, 'base': dict(REST), 'keys': {
        0: {'hips.ty': -0.06, 'thighL.rx': -0.3, 'thighR.rx': -0.35, 'shinL.rx': 0.6, 'shinR.rx': 0.65, 'torso.rx': 0.15, 'upperL.rz': -0.6, 'upperR.rz': 0.6, 'upperL.rx': -0.3, 'upperR.rx': -0.3, 'head.rx': 0.0, 'pack.rx': 0.0},
        2: {'hips.ty': -0.2, 'thighL.rx': -0.75, 'thighR.rx': -0.8, 'shinL.rx': 1.35, 'shinR.rx': 1.4, 'torso.rx': 0.42, 'upperL.rz': -0.5, 'upperR.rz': 0.5, 'upperL.rx': -0.5, 'upperR.rx': -0.5, 'foreL.rx': -0.6, 'foreR.rx': -0.6, 'head.rx': -0.15, 'pack.rx': 0.1},
        5: {'hips.ty': -0.16, 'thighL.rx': -0.6, 'thighR.rx': -0.65, 'shinL.rx': 1.1, 'shinR.rx': 1.15, 'torso.rx': 0.32, 'pack.rx': -0.04},
        12: {'hips.ty': 0.0, 'thighL.rx': 0.0, 'thighR.rx': 0.0, 'shinL.rx': 0.05, 'shinR.rx': 0.05, 'torso.rx': 0.0, 'upperL.rz': -0.12, 'upperR.rz': 0.12, 'upperL.rx': 0.0, 'upperR.rx': 0.0, 'foreL.rx': -0.12, 'foreR.rx': -0.12, 'head.rx': 0.0, 'pack.rx': 0.0},
    }})
    # ---- hurt: thrown back by the hit, head snapping, then recovering ----
    C.append({'name': 'hurt', 'fps': 24, 'len': 8, 'loop': False, 'base': dict(REST), 'keys': {
        0: {'root.rx': 0.0, 'torso.rx': 0.0, 'head.rx': 0.0, 'hips.ty': 0.0, 'upperL.rz': -0.12, 'upperR.rz': 0.12, 'shinL.rx': 0.05, 'shinR.rx': 0.05},
        2: {'root.rx': -0.2, 'torso.rx': -0.3, 'head.rx': -0.35, 'hips.ty': -0.05, 'upperL.rz': -0.55, 'upperR.rz': 0.5, 'shinL.rx': 0.35, 'shinR.rx': 0.3, 'pack.rx': 0.08},
        8: {'root.rx': 0.0, 'torso.rx': 0.0, 'head.rx': 0.0, 'hips.ty': 0.0, 'upperL.rz': -0.12, 'upperR.rz': 0.12, 'shinL.rx': 0.05, 'shinR.rx': 0.05, 'pack.rx': 0.0},
    }})
    # ---- death: the knees give way, a stagger, then falling on the back and lying still ----
    C.append({'name': 'death', 'fps': 24, 'len': 30, 'loop': False, 'base': dict(REST), 'keys': {
        0: {'root.rx': 0.0, 'root.ty': 0.0, 'hips.ty': 0.0, 'thighL.rx': 0.0, 'thighR.rx': 0.0, 'shinL.rx': 0.05, 'shinR.rx': 0.05, 'torso.rx': 0.0, 'head.rx': 0.0, 'upperL.rz': -0.12, 'upperR.rz': 0.12},
        5: {'root.rx': 0.05, 'hips.ty': -0.18, 'thighL.rx': -0.5, 'thighR.rx': -0.35, 'shinL.rx': 1.0, 'shinR.rx': 0.8, 'torso.rx': 0.35, 'head.rx': 0.3, 'upperL.rz': -0.3, 'upperR.rz': 0.35},
        10: {'root.rx': -0.3, 'hips.ty': -0.12, 'torso.rx': 0.1, 'head.rx': 0.1, 'upperL.rz': -0.6, 'upperR.rz': 0.7, 'upperL.rx': -0.6, 'upperR.rx': -0.4},
        20: {'root.rx': -1.45, 'root.ty': 0.15, 'hips.ty': 0.0, 'thighL.rx': -0.35, 'thighR.rx': -0.15, 'shinL.rx': 0.6, 'shinR.rx': 0.3, 'torso.rx': -0.1, 'head.rx': -0.35, 'upperL.rz': -1.0, 'upperR.rz': 0.9, 'upperL.rx': -0.2, 'upperR.rx': 0.1},
        24: {'root.rx': -1.38, 'head.rx': -0.25, 'thighL.rx': -0.3},
        30: {'root.rx': -1.45, 'head.rx': -0.3, 'thighL.rx': -0.25, 'upperL.rz': -1.05, 'upperR.rz': 0.95},
    }})
    return C


# ---------------------------------------------------------------------------------------------
# The creatures. Legs are numbered as in the game: 0-2 on the right (back, middle, front), 3-5 on the left;
# a leg's ry > 0 swings it backward, rz > 0 lifts it (the same on both sides: the game mirrors the left ones).
# Six legs walk in two tripods: 0, 2, 4 together, then 1, 3, 5.
# ---------------------------------------------------------------------------------------------
TRI_A, TRI_B = (0, 2, 4), (1, 3, 5)

def insect_char(name, body_y, head_off, leg_x, leg_y, leg_dz, leg_sc, root_sc=1.0, head_sc=None):
    B = [('root', None, (0, 0, 0), ['rx', 'rz'], None), ('body', 'root', (0, body_y, 0), ['ty', 'rx', 'rz'], 'body'),
         ('head', 'body', head_off, ['rx', 'ry'], 'head')]
    opts = {'root': {'sc': (root_sc, root_sc, root_sc)}} if root_sc != 1 else {}
    if head_sc: opts['head'] = {'sc': (head_sc, head_sc, head_sc)}
    for i in range(6):
        sd = 1 if i < 3 else -1; zo = ((i % 3) - 1) * leg_dz
        B.append(('leg%d' % i, 'root', (sd * leg_x, leg_y, zo), ['ry', 'rz'], 'leg%d' % i))
        opts['leg%d' % i] = {'sc': (sd * leg_sc[0], leg_sc[1], leg_sc[2])}
    return Char(name, B, opts)

def splay(i, k): return (i % 3 - 1) * -k   # front legs point forward, back legs backward

def tripod_walk(n, k_splay, swing, lift, bob, extra=None):
    """A six-legged walk cycle of n frames: each tripod pushes back on the ground, then lifts and swings forward."""
    keys = {}
    for i in range(6):
        off = 0 if i in TRI_A else n // 2
        b = splay(i, k_splay)
        for f, ry, rz in ((0, b - swing, 0.0), (n // 2, b + swing, 0.0), (n // 2 + n // 4, b, lift)):
            keys.setdefault((f + off) % n, {})['leg%d.ry' % i] = ry
            keys.setdefault((f + off) % n, {})['leg%d.rz' % i] = rz
    for f in (0, n // 2): keys.setdefault(f, {})['body.ty'] = -bob
    for f in (n // 4, n // 2 + n // 4): keys.setdefault(f, {})['body.ty'] = bob
    keys.setdefault(n // 4, {})['body.rz'] = 0.03; keys.setdefault(n // 2 + n // 4, {})['body.rz'] = -0.03
    keys.setdefault(n // 4, {})['head.ry'] = 0.06; keys.setdefault(n // 2 + n // 4, {})['head.ry'] = -0.06
    for f, d in (extra or {}).items(): keys.setdefault(f, {}).update(d)
    return keys

def legs_pose(k_splay, ry=0.0, rz=0.0, front=None, which=range(6)):
    d = {}
    for i in which:
        d['leg%d.ry' % i] = splay(i, k_splay) + ry; d['leg%d.rz' % i] = rz
        if front and i % 3 == 2: d['leg%d.ry' % i] += front[0]; d['leg%d.rz' % i] = front[1]
    return d

def swarm_clips():
    base = legs_pose(0.35)
    return [
        {'name': 'walk', 'fps': 24, 'len': 8, 'loop': True, 'base': base, 'keys': tripod_walk(8, 0.35, 0.32, 0.4, 0.03, {0: {'head.rx': 0.04}, 4: {'head.rx': -0.02}})},
        # the lunge: rearing on the back legs, front legs and jaws up, then snapping down
        {'name': 'lunge', 'fps': 24, 'len': 10, 'loop': False, 'base': base, 'keys': {
            0: dict(legs_pose(0.35), **{'root.rx': 0.0, 'head.rx': 0.0, 'body.ty': 0.0}),
            3: dict(legs_pose(0.35, front=(-0.5, 0.8)), **{'root.rx': -0.25, 'head.rx': -0.45, 'body.ty': 0.08}),
            7: dict(legs_pose(0.35, front=(-0.7, 0.1)), **{'root.rx': 0.3, 'head.rx': 0.25, 'body.ty': -0.04}),
            10: dict(legs_pose(0.35), **{'root.rx': 0.25, 'head.rx': 0.1, 'body.ty': 0.0})}},
    ]

def armor_clips():
    base = legs_pose(0.4)
    return [
        {'name': 'walk', 'fps': 24, 'len': 20, 'loop': True, 'base': base, 'keys': tripod_walk(20, 0.4, 0.28, 0.3, 0.025)},
        {'name': 'charge', 'fps': 24, 'len': 8, 'loop': True, 'base': dict(base, **{'body.rx': 0.12, 'head.rx': 0.15}), 'keys': tripod_walk(8, 0.4, 0.42, 0.45, 0.05)},
        # stunned: legs buckled, the shell wobbling side to side
        {'name': 'stun', 'fps': 24, 'len': 12, 'loop': True, 'base': base, 'keys': {
            0: dict(legs_pose(0.4, rz=-0.25), **{'root.rz': 0.07, 'body.ty': -0.12, 'head.rx': 0.35, 'head.ry': 0.2}),
            6: dict(legs_pose(0.4, rz=-0.18), **{'root.rz': -0.07, 'body.ty': -0.1, 'head.rx': 0.3, 'head.ry': -0.2})}},
    ]

def spit_char():
    B = [('root', None, (0, 0, 0), [], None), ('body', 'root', (0, 1.15, 0), ['ty', 'rx', 'rz'], 'body')]
    opts = {}
    for i in range(3):
        B.append(('leg%d' % i, 'root', (0, 0.9, 0), ['ry', 'rz'], 'leg%d' % i))
        opts['leg%d' % i] = {'ry0': (i / 3) * 2 * math.pi + 0.5, 'sc': (1.6, 1.9, 1.6)}
    return Char('spit', B, opts, {'dist': 6.5, 'target': (0, 0.9, 0)})

def spit_clips():
    keys = {}
    n = 18
    for i in range(3):   # the legs step one after the other
        f0 = i * 6
        for f, ry, rz in ((f0, 0.12, 0.0), (f0 + 3, 0.0, 0.3), (f0 + 6, -0.12, 0.0)):
            keys.setdefault(f % n, {})['leg%d.ry' % i] = ry; keys.setdefault(f % n, {})['leg%d.rz' % i] = rz
    for k, f in enumerate((0, 6, 12)):
        keys.setdefault(f, {}).update({'body.rz': 0.06 * (k - 1), 'body.ty': -0.04})
        keys.setdefault(f + 3, {}).update({'body.ty': 0.03, 'body.rx': 0.03 * (1 if k % 2 else -1)})
    return [
        {'name': 'walk', 'fps': 24, 'len': n, 'loop': True, 'base': {}, 'keys': keys},
        # the spit: rearing back as the sac fills, then throwing the head forward
        {'name': 'spit', 'fps': 24, 'len': 14, 'loop': False, 'base': {}, 'keys': {
            0: {'body.rx': 0.0, 'body.ty': 0.0, 'leg0.rz': 0.0, 'leg1.rz': 0.0, 'leg2.rz': 0.0},
            6: {'body.rx': -0.3, 'body.ty': -0.12, 'leg0.rz': -0.15, 'leg1.rz': -0.15, 'leg2.rz': -0.15},
            9: {'body.rx': 0.35, 'body.ty': 0.05},
            14: {'body.rx': 0.0, 'body.ty': 0.0, 'leg0.rz': 0.0, 'leg1.rz': 0.0, 'leg2.rz': 0.0}}},
    ]

def fly_char():
    B = [('root', None, (0, 0, 0), [], None), ('body', 'root', (0, 0, 0), ['ty', 'rx', 'rz'], 'body'),
         ('wingL', 'body', (-0.2, 0.1, 0), ['ry', 'rz'], 'wingL'), ('wingR', 'body', (0.2, 0.1, 0), ['ry', 'rz'], 'wingR')]
    return Char('fly', B, {'wingL': {'sc': (-1, 1, 1)}, 'wingR': {'sc': (1, 1, 1)}}, {'dist': 6, 'target': (0, 0, -0.2), 'yaw': 0.6})

def fly_clips():
    def flap(f, rz, ry): return {f: {'wingL.rz': rz, 'wingR.rz': rz, 'wingL.ry': ry, 'wingR.ry': ry}}
    keys = {}
    # a figure of eight: up and swept back, down and forward; the body bobs against the stroke
    for f, rz, ry in ((0, 0.75, 0.25), (2, 0.1, 0.0), (4, -0.65, -0.2), (6, 0.0, 0.05)):
        keys.update(flap(f, rz, ry))
    keys[0].update({'body.ty': -0.05}); keys[4].update({'body.ty': 0.06})
    dive = {0: {'wingL.rz': -0.2, 'wingR.rz': -0.2, 'wingL.ry': 0.7, 'wingR.ry': 0.7, 'body.rx': 0.0},
            2: {'wingL.rz': -0.1, 'wingR.rz': -0.1, 'wingL.ry': 0.8, 'wingR.ry': 0.8}}
    return [{'name': 'fly', 'fps': 24, 'len': 8, 'loop': True, 'base': {}, 'keys': keys},
            {'name': 'dive', 'fps': 24, 'len': 4, 'loop': True, 'base': {}, 'keys': dive}]

def boss_char():
    BS = 1.65
    B = [('root', None, (0, 0, 0), [], None), ('body', 'root', (0, 0, 0), ['ty', 'rx'], None),
         ('tho', 'body', (0, 2.4 * BS, 1.0 * BS), ['rx'], 'tho'), ('abd', 'body', (0, 2.6 * BS, -2.2 * BS), ['rx', 'ry'], 'abd'),
         ('head', 'body', (0, 3.1 * BS, 2.4 * BS), ['rx', 'ry'], 'head')]
    opts = {'tho': {'sc': (BS, BS, BS)}, 'abd': {'sc': (BS, BS, BS)}, 'head': {'sc': (BS, BS, BS)}}
    for i in range(6):
        sd = 1 if i < 3 else -1; zo = [1.2, 0, -1.4][i % 3]
        B.append(('leg%d' % i, 'root', (sd * 0.9 * BS, 1.4 * BS, zo * BS), ['ry', 'rz'], 'leg%d' % i))
        opts['leg%d' % i] = {'sc': (sd * BS, BS, BS)}
    return Char('boss', B, opts, {'dist': 30, 'target': (0, 4, 0), 'size': (360, 260), 'yaw': 0.8})

def boss_clips():
    def walk(n, swing, lift, bob):
        keys = tripod_walk(n, 0.45, swing, lift, bob)
        for f in list(keys):   # the walk of a heavy body: the abdomen sways and the head nods late
            if 'body.ty' in keys[f]:
                up = keys[f]['body.ty'] > 0
                keys[f]['abd.rx'] = -0.15 + (0.05 if up else -0.03); keys[f]['head.rx'] = 0.06 if up else -0.04
            keys[f].pop('head.ry', None); keys[f].pop('body.rz', None)
        return keys
    base = dict(legs_pose(0.45), **{'abd.rx': -0.15})
    return [
        {'name': 'idle', 'fps': 24, 'len': 48, 'loop': True, 'base': base, 'keys': {
            0: {'body.ty': 0.0, 'abd.rx': -0.15, 'head.ry': 0.0}, 24: {'body.ty': -0.12, 'abd.rx': -0.1, 'head.ry': 0.12}}},
        {'name': 'walk', 'fps': 24, 'len': 36, 'loop': True, 'base': base, 'keys': walk(36, 0.25, 0.3, 0.15)},
        {'name': 'charge', 'fps': 24, 'len': 14, 'loop': True, 'base': dict(base, **{'body.rx': 0.08, 'head.rx': 0.2}), 'keys': walk(14, 0.38, 0.45, 0.25)},
        # the roar: front legs raised and spread, head thrown back, abdomen shaking
        {'name': 'roar', 'fps': 24, 'len': 8, 'loop': True, 'base': base, 'keys': {
            0: dict(legs_pose(0.45, front=(-0.3, 0.7)), **{'head.rx': -0.45, 'head.ry': 0.05, 'abd.rx': -0.05, 'abd.ry': 0.04}),
            4: dict(legs_pose(0.45, front=(-0.4, 0.8)), **{'head.rx': -0.5, 'head.ry': -0.05, 'abd.rx': -0.1, 'abd.ry': -0.04})}},
    ]

# ---------------------------------------------------------------------------------------------
# The animals of the open planet (models in animali.py). The grazer walks on four two-jointed legs:
# thigh rx < 0 = forward, shin rx > 0 = knee folded (hoof going back); neck rx > 0 = head down.
# Its gaits are keyed on every frame from the step pattern below, so every leg keeps its own timing.
# ---------------------------------------------------------------------------------------------
GRAZER_HIPS = [(0.3, 1.15, 0.55), (0.3, 1.15, -0.55), (-0.3, 1.15, 0.55), (-0.3, 1.15, -0.55)]
def grazer_char():
    B = [('root', None, (0, 0, 0), [], None), ('body', 'root', (0, 1.25, 0), ['ty', 'rx', 'rz'], 'body'),
         ('neck', 'body', (0, 0.25, 0.75), ['rx', 'ry'], 'neck'), ('tail', 'body', (0, 0.1, -0.8), ['rx', 'ry'], 'tail')]
    for i, h in enumerate(GRAZER_HIPS):
        B.append(('thigh%d' % i, 'root', h, ['rx'], 'thigh%d' % i))
        B.append(('shin%d' % i, 'thigh%d' % i, (0, -0.55, 0), ['rx'], 'shin%d' % i))
    return Char('grazer', B, {}, {'dist': 7, 'target': (0, 1.2, 0), 'size': (260, 240), 'yaw': 1.2})

def gait(n, phases, swing, lift, stance=0.62, extra=None):
    """A four-legged gait of n frames: each leg pushes back on the ground for `stance` of the cycle, then folds
    its knee and swings forward; phases = where each leg (0 RF, 1 RH, 2 LF, 3 LH) starts its stance."""
    keys = {}
    for f in range(n):
        d = keys.setdefault(f, {})
        for i, ph in enumerate(phases):
            u = (f / n - ph) % 1.0
            if u < stance: th = -swing + 2 * swing * (u / stance); sh = 0.08
            else:
                v = (u - stance) / (1 - stance); e = v * v * (3 - 2 * v)
                th = swing - 2 * swing * e; sh = 0.08 + lift * math.sin(math.pi * v)
            d['thigh%d.rx' % i] = th; d['shin%d.rx' % i] = sh
        if extra: d.update(extra(f / n))
    return keys

def grazer_clips():
    walk = gait(24, (0.75, 0.5, 0.25, 0.0), 0.3, 0.85, extra=lambda t: {
        'body.ty': -0.02 * math.cos(4 * math.pi * t), 'body.rz': 0.025 * math.sin(2 * math.pi * t),
        'neck.rx': 0.05 * math.sin(4 * math.pi * t + 0.6), 'tail.ry': 0.15 * math.sin(2 * math.pi * t)})
    run = gait(12, (0.0, 0.55, 0.1, 0.45), 0.55, 1.25, stance=0.45, extra=lambda t: {
        'body.ty': 0.06 * math.sin(2 * math.pi * t), 'body.rx': 0.07 * math.sin(2 * math.pi * t + 1.2),
        'neck.rx': 0.3 + 0.08 * math.sin(2 * math.pi * t + 2.0), 'tail.rx': -0.35, 'tail.ry': 0.1 * math.sin(2 * math.pi * t)})
    graze = {}
    for f in range(0, 48, 6):
        t = f / 48
        graze[f] = {'neck.rx': 1.08 + 0.07 * math.sin(4 * math.pi * t), 'neck.ry': 0.12 * math.sin(2 * math.pi * t),
                    'body.ty': -0.03, 'body.rx': 0.04, 'tail.ry': 0.3 * math.sin(2 * math.pi * t)}
    stand = {('thigh%d.rx' % i): 0.0 for i in range(4)}; stand.update({('shin%d.rx' % i): 0.06 for i in range(4)})
    idle = {0: {'neck.rx': 0.0, 'neck.ry': 0.0, 'body.ty': 0.0, 'tail.ry': 0.2}, 18: {'neck.rx': -0.1, 'neck.ry': 0.45, 'body.ty': 0.015, 'tail.ry': -0.2},
            36: {'neck.rx': 0.0, 'neck.ry': 0.0, 'body.ty': 0.0, 'tail.ry': 0.2}, 54: {'neck.rx': -0.08, 'neck.ry': -0.45, 'body.ty': 0.015, 'tail.ry': -0.2}}
    return [
        {'name': 'walk', 'fps': 24, 'len': 24, 'loop': True, 'base': {}, 'keys': walk},
        {'name': 'run', 'fps': 24, 'len': 12, 'loop': True, 'base': {}, 'keys': run},
        {'name': 'graze', 'fps': 24, 'len': 48, 'loop': True, 'base': stand, 'keys': graze},
        {'name': 'idle', 'fps': 24, 'len': 72, 'loop': True, 'base': stand, 'keys': idle},
    ]

# the jelly: the bell rises with each pulse and sinks slowly, the tentacles trail and curl one after the other
JELLY_TENT = [(math.cos(a) * 0.3, -0.05, math.sin(a) * 0.3) for a in (0.785, 2.356, 3.927, 5.498)]
def jelly_char():
    B = [('root', None, (0, 0, 0), [], None), ('bell', 'root', (0, 0, 0), ['ty', 'rx', 'rz'], 'bell')]
    for i, p in enumerate(JELLY_TENT): B.append(('t%d' % i, 'bell', p, ['rx', 'rz'], 't%d' % i))
    return Char('jelly', B, {}, {'dist': 5.5, 'target': (0, -0.5, 0), 'size': (220, 300), 'yaw': 0.7})

def jelly_clips():
    keys = {}
    for f in range(0, 48, 4):
        t = f / 48; d = {}
        d['bell.ty'] = 0.22 * (math.sin(2 * math.pi * t) if t < 0.25 else math.cos(2 * math.pi * (t - 0.25) / 1.5) * 1.0) if t < 1 else 0
        d['bell.rx'] = 0.05 * math.sin(2 * math.pi * t); d['bell.rz'] = 0.05 * math.cos(2 * math.pi * t)
        for i, (x, _, z) in enumerate(JELLY_TENT):
            w = 2 * math.pi * t - i * 0.9; out = -0.12 * math.cos(2 * math.pi * t)   # spread on the pulse, then trail in
            d['t%d.rx' % i] = 0.14 * math.sin(w) + out * (1 if z > 0 else -1)
            d['t%d.rz' % i] = 0.14 * math.cos(w) - out * (1 if x > 0 else -1)
        keys[f] = d
    return [{'name': 'swim', 'fps': 24, 'len': 48, 'loop': True, 'base': {}, 'keys': keys}]

# ---------------------------------------------------------------------------------------------
def run_char(ch, clips, rigname, extra=(), prev=None):
    prev = prev or ch.view
    reset()
    ob = build_armature(ch)
    if PREVIEW: skin_mesh(ob, ch, rigname, extra)
    out = {'ch': ch.chan_names(), 'clips': {}}
    for clip in clips:
        make_action(ob, ch, clip)
        rows = sample(ob, ch, clip)
        out['clips'][clip['name']] = {'fps': clip['fps'], 'loop': clip['loop'], 'rows': [[round(v, 4) for v in r] for r in rows]}
        if PREVIEW:
            p = prev or {}
            render_sheet(ob, ch, clip, OUT + 'anim_%s_%s.jpg' % (ch.name, clip['name']), **p)
        print('clip', ch.name, clip['name'], len(rows), 'frames')
    return out

if __name__ == '__main__':
    allc = {}
    if not ONLY or 'astro' in ONLY:
        allc['astro'] = run_char(astro_char(), astro_clips(), 'astro', extra=(('visor', 'head'),))
    if not ONLY or 'swarm' in ONLY:
        c = insect_char('swarm', 0.45, (0, 0.05, 0.5), 0.25, 0.45, 0.28, (1, 1, 1)); c.view = {'dist': 3.6, 'target': (0, 0.35, 0), 'size': (240, 200), 'yaw': 0.7}
        allc['swarm'] = run_char(c, swarm_clips(), 'swarm')
    if not ONLY or 'armor' in ONLY:
        c = insect_char('armor', 0.55 * 1.2, (0, -0.05 * 1.2, 1.05 * 1.2), 0.7 * 1.2, 0.55 * 1.2, 0.6 * 1.2, (1.5 * 1.2, 1.4 * 1.2, 1.5 * 1.2), head_sc=1.3 * 1.2)
        c.opts['body'] = {'sc': (1.2, 1.2, 1.2)}; c.view = {'dist': 8, 'target': (0, 0.7, 0), 'size': (260, 200), 'yaw': 0.7}
        allc['armor'] = run_char(c, armor_clips(), 'armor')
    if not ONLY or 'spit' in ONLY:
        allc['spit'] = run_char(spit_char(), spit_clips(), 'spit')
    if not ONLY or 'fly' in ONLY:
        allc['fly'] = run_char(fly_char(), fly_clips(), 'fly')
    if not ONLY or 'boss' in ONLY:
        allc['boss'] = run_char(boss_char(), boss_clips(), 'boss')
    if not ONLY or 'grazer' in ONLY:
        allc['grazer'] = run_char(grazer_char(), grazer_clips(), 'grazer')
    if not ONLY or 'jelly' in ONLY:
        allc['jelly'] = run_char(jelly_char(), jelly_clips(), 'jelly')
    path = OUT + 'animazioni.json'
    old = json.load(open(path)) if os.path.exists(path) else {}
    old.update(allc); json.dump(old, open(path, 'w'))
    print('saved', path)
