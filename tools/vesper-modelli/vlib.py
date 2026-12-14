# Small modelling library for the Vesper characters, on top of bpy.
# Everything is built directly in GAME coordinates: Y up, the character faces +Z.
import bpy, bmesh, math, json, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

OBJS = []          # objects of the rig being built
MATS = {}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OBJS.clear(); MATS.clear()

def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def mat(name, col, emit=0.0, rough=0.6):
    """A material: colour (hex) and emission strength as the game uses it (0 = none)."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); c = hexc(col)
    m.diffuse_color = (*c, 1); m["col"] = c; m["emit"] = emit
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    lin = tuple(x ** 2.2 for x in c)
    b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Roughness"].default_value = rough
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*lin, 1); b.inputs["Emission Strength"].default_value = emit * 2
    MATS[name] = m; return m

def _obj(name, me, m, bone=None, bones=None):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m is not None: o.data.materials.append(m)
    o["bone"] = bone or ""; o["bones"] = json.dumps(bones or [])
    OBJS.append(o); return o

def from_bm(name, bm, m, **kw):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return _obj(name, me, m, **kw)

def V(*a): return Vector(a)

# ---------- primitives ----------
def ellipsoid(name, c, r, m, seg=12, rings=8, **kw):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1)
    for v in bm.verts: v.co = V(v.co.x * r[0], v.co.z * r[1], v.co.y * r[2]) + V(*c)
    return from_bm(name, bm, m, **kw)

def cyl(name, p0, p1, r0, r1, m, seg=10, caps=True, **kw):
    """Cylinder/cone between two points."""
    p0, p1 = V(*p0), V(*p1); d = p1 - p0; L = d.length
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r0, radius2=r1, depth=L)
    q = V(0, 0, 1).rotation_difference(d.normalized())
    for v in bm.verts: v.co = q @ v.co + (p0 + p1) / 2
    return from_bm(name, bm, m, **kw)

def box(name, c, s, m, bevel=0.0, seg=2, taper=None, **kw):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        x, y, z = v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]
        if taper and v.co.y > 0: x *= taper[0]; z *= taper[1]
        v.co = V(x, y, z) + V(*c)
    o = from_bm(name, bm, m, **kw)
    if bevel > 0:
        md = o.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'
    return o

def torus(name, c, R, r, m, seg=16, rseg=6, axis='Y', **kw):
    bm = bmesh.new()
    verts = []
    for i in range(seg):
        a = i / seg * 2 * math.pi; row = []
        for j in range(rseg):
            b = j / rseg * 2 * math.pi
            x = (R + r * math.cos(b)) * math.cos(a); z = (R + r * math.cos(b)) * math.sin(a); y = r * math.sin(b)
            p = V(x, y, z)
            if axis == 'Z': p = V(x, z, y)
            if axis == 'X': p = V(y, x, z)
            row.append(bm.verts.new(p + V(*c)))
        verts.append(row)
    for i in range(seg):
        for j in range(rseg):
            a, b = verts[i][j], verts[(i + 1) % seg][j]; cc, d = verts[(i + 1) % seg][(j + 1) % rseg], verts[i][(j + 1) % rseg]
            bm.faces.new((a, b, cc, d))
    o = from_bm(name, bm, m, **kw); o["keep"] = True   # thin rings break when decimated: keep them, made light
    return o

def skin(name, pts, edges, radii, m, subsurf=1, **kw):
    """Organic tubes: a vertex/edge skeleton with a Skin modifier (radii per point: (rx, rz))."""
    me = bpy.data.meshes.new(name); me.from_pydata([V(*p) for p in pts], edges, []); me.update()
    o = _obj(name, me, m, **kw)
    sm = o.modifiers.new("sk", "SKIN"); sm.use_smooth_shade = True
    for i, r in enumerate(radii):
        o.data.skin_vertices[0].data[i].radius = r if isinstance(r, (tuple, list)) else (r, r)
    o.data.skin_vertices[0].data[0].use_root = True
    if subsurf: s = o.modifiers.new("ss", "SUBSURF"); s.levels = subsurf; s.render_levels = subsurf
    return o

def tube(name, pts, r, m, sides=6, sub=3, closed=False, **kw):
    """A light round tube along a smooth curve through pts (Catmull-Rom), r = radius or list of radii."""
    P = [V(*p) for p in pts]; n = len(P)
    rs = r if isinstance(r, (list, tuple)) else [r] * n
    curve, rads = [], []
    segs = n if closed else n - 1
    for i in range(segs):
        p0, p1, p2, p3 = P[(i - 1) % n if closed else max(i - 1, 0)], P[i], P[(i + 1) % n], P[(i + 2) % n if closed else min(i + 2, n - 1)]
        for k in range(sub):
            t = k / sub; t2, t3 = t * t, t * t * t
            curve.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
            rads.append(rs[i] + (rs[(i + 1) % n] - rs[i]) * t)
    if not closed: curve.append(P[-1]); rads.append(rs[-1])
    bm = bmesh.new(); rings = []; N = len(curve); prev = None
    for i, c in enumerate(curve):
        d = (curve[(i + 1) % N] - curve[i - 1]) if closed else (curve[min(i + 1, N - 1)] - curve[max(i - 1, 0)])
        d.normalize()
        if prev is None: prev = d.orthogonal().normalized()
        u = (prev - d * prev.dot(d)).normalized(); w = d.cross(u); prev = u
        rings.append([bm.verts.new(c + (u * math.cos(a) + w * math.sin(a)) * rads[i]) for a in (j / sides * 2 * math.pi for j in range(sides))])
    for i in range(N if closed else N - 1):
        A, B2 = rings[i], rings[(i + 1) % N]
        for j in range(sides): bm.faces.new((A[j], A[(j + 1) % sides], B2[(j + 1) % sides], B2[j]))
    if not closed:
        for ring, rev in ((rings[0], True), (rings[-1], False)):
            c = bm.verts.new(sum((v.co for v in ring), V(0, 0, 0)) / sides)
            for j in range(sides):
                f = (c, ring[(j + 1) % sides], ring[j]) if rev else (c, ring[j], ring[(j + 1) % sides])
                bm.faces.new(f)
    o = from_bm(name, bm, m, **kw); o["keep"] = True
    return o

def lathe(name, prof, m, seg=12, c=(0, 0, 0), axis='Y', scale=(1, 1), **kw):
    """Surface of revolution: prof = [(r, h), ...] from bottom to top."""
    bm = bmesh.new(); rows = []
    for (r, h) in prof:
        row = []
        for i in range(seg):
            a = i / seg * 2 * math.pi
            if r <= 1e-6: row = [bm.verts.new(V(c[0], c[1] + h, c[2]))]; break
            row.append(bm.verts.new(V(c[0] + math.cos(a) * r * scale[0], c[1] + h, c[2] + math.sin(a) * r * scale[1])))
        rows.append(row)
    for k in range(len(rows) - 1):
        A, B = rows[k], rows[k + 1]
        for i in range(seg):
            if len(A) == 1: bm.faces.new((A[0], B[(i + 1) % seg], B[i]))
            elif len(B) == 1: bm.faces.new((A[i], A[(i + 1) % seg], B[0]))
            else: bm.faces.new((A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]))
    o = from_bm(name, bm, m, **kw)
    return o

def smooth(o, angle=40):
    """angle 0 = flat facets, 180 = fully smooth, otherwise smooth with edges sharper than angle kept hard."""
    o["sharp"] = angle
    for p in o.data.polygons: p.use_smooth = angle != 0
    if 0 < angle < 180: o.data.set_sharp_from_angle(angle=math.radians(angle))
    return o

def subsurf(o, lv=1):
    s = o.modifiers.new("ss", "SUBSURF"); s.levels = lv; s.render_levels = lv; return o

def displace(o, strength=0.05, size=0.3, seed=1):
    t = bpy.data.textures.new("n%d" % seed, 'VORONOI') if False else bpy.data.textures.new("n%d" % seed, 'CLOUDS')
    t.noise_scale = size; t.noise_depth = 1
    d = o.modifiers.new("dp", "DISPLACE"); d.texture = t; d.strength = strength; d.mid_level = 0.5; d.texture_coords = 'GLOBAL'
    return o

def decimate(o, ratio):
    d = o.modifiers.new("dc", "DECIMATE"); d.ratio = ratio; return o

def xform(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), pivot=(0, 0, 0)):
    """Transform mesh data around a pivot (rot in radians, XYZ Euler)."""
    from mathutils import Euler
    M = Matrix.Translation(V(*loc)) @ Matrix.Translation(V(*pivot)) @ Euler(rot, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1)) @ Matrix.Translation(-V(*pivot))
    o.data.transform(M); return o

def mirror_x(o, name=None):
    """A mirrored copy (x -> -x), with bone names L<->R swapped by the caller."""
    me = o.data.copy(); me.transform(Matrix.Diagonal((-1, 1, 1, 1))); me.flip_normals()
    n = bpy.data.objects.new(name or o.name + "_m", me); bpy.context.scene.collection.objects.link(n)
    for md in o.modifiers:
        nm = n.modifiers.new(md.name, md.type)
        for a in ("levels", "render_levels", "width", "segments", "limit_method", "ratio", "strength", "mid_level", "texture", "texture_coords", "use_smooth_shade"):
            if hasattr(md, a):
                try: setattr(nm, a, getattr(md, a))
                except Exception: pass
    if o.modifiers.get("sk"):
        for i, sv in enumerate(o.data.skin_vertices[0].data):
            n.data.skin_vertices[0].data[i].radius = sv.radius
            n.data.skin_vertices[0].data[i].use_root = sv.use_root
    for k in ("bone", "bones", "sharp"):
        if k in o: n[k] = o[k]
    OBJS.append(n); return n

# ---------- export ----------
def _seg_dist(p, a, b):
    ab = b - a; L2 = ab.length_squared
    t = 0 if L2 == 0 else max(0, min(1, (p - a).dot(ab) / L2))
    return (p - (a + ab * t)).length

def apply_budget(target):
    """Polygon budget: a decimation on the bigger pieces, the small ones stay as they are."""
    if not target: return
    dg = bpy.context.evaluated_depsgraph_get(); cnt = {}
    for o in OBJS:
        if o.modifiers.get("budget") or o.get("keep"): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles(); cnt[o.name] = len(me.loop_triangles); ev.to_mesh_clear()
    if not cnt: return
    keep = [o.name for o in OBJS if o.get('keep') and o.name in cnt]
    small = sum(c for k, c in cnt.items() if c <= 60 or k in keep); big = sum(c for k, c in cnt.items() if c > 60 and k not in keep)
    r = max(0.05, min(1.0, (target - small) / max(1, big)))
    if r < 1:
        for o in OBJS:
            if cnt.get(o.name, 0) > 60 and not o.get("keep"):
                d = o.modifiers.new("budget", "DECIMATE"); d.ratio = max(r, 24 / cnt[o.name])
        dg.update()

def export(path, rig):
    """rig = {"bones": [{"name", "M": 16 floats col-major, "seg": [a, b]}], "pairs": [[i, j]], "blend": w, "ao": dist}
    Writes vertices with bone weights and the positions local to each bone."""
    apply_budget(rig.get("target"))
    dg = bpy.context.evaluated_depsgraph_get()
    names = [b["name"] for b in rig["bones"]]
    Ms = [Matrix([b["M"][0:4], b["M"][4:8], b["M"][8:12], b["M"][12:16]]).transposed() for b in rig["bones"]]
    Mi = [m.inverted() for m in Ms]
    segs = [(V(*b["seg"][0]), V(*b["seg"][1])) for b in rig["bones"]]
    pairs = set()
    for a, b in rig.get("pairs", []): pairs.add((names.index(a), names.index(b))); pairs.add((names.index(b), names.index(a)))
    blend = rig.get("blend", 0.06)
    # gather triangles of all objects (evaluated, world space = game space)
    allv, alln, allc, alle, allw, tris = [], [], [], [], [], []
    bvh_v, bvh_t = [], []
    pal = {}
    stats = {}
    for o in OBJS:
        if o.get("skip"): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        me.calc_loop_triangles()
        sharp = o.get("sharp", 0)
        bone = o.get("bone", ""); cand = json.loads(o.get("bones", "[]"))
        # per-loop normals (smooth/sharp as authored)
        cn = [Vector(c.vector) for c in me.corner_normals] if hasattr(me, "corner_normals") else None
        key = {}
        base = len(allv); local = 0
        for lt in me.loop_triangles:
            mi = me.materials[lt.material_index] if me.materials else None
            col = tuple(mi["col"]) if mi else (1, 1, 1); emi = float(mi["emit"]) if mi else 0.0
            pk = (round(col[0], 3), round(col[1], 3), round(col[2], 3), round(emi, 2))
            if pk not in pal: pal[pk] = len(pal)
            tri = []
            for k in range(3):
                vi = lt.vertices[k]; li = lt.loops[k]
                p = me.vertices[vi].co.copy()
                if sharp == 0: n = lt.normal.copy()          # flat
                elif sharp >= 180: n = me.vertices[vi].normal.copy()
                else: n = cn[li].copy() if cn else lt.normal.copy()
                kk = (vi, round(n.x, 3), round(n.y, 3), round(n.z, 3), pal[pk])
                if kk not in key:
                    key[kk] = len(allv); allv.append(p); alln.append(n); allc.append(pal[pk]); alle.append((bone, cand))
                tri.append(key[kk])
            tris.append(tri)
        nv = len(me.vertices)
        for t in me.loop_triangles: bvh_t.append([len(bvh_v) + i for i in t.vertices])
        bvh_v.extend([v.co.copy() for v in me.vertices])
        stats[o.name] = len(me.loop_triangles)
        ev.to_mesh_clear()
    # ambient occlusion from the whole rig
    bvh = BVHTree.FromPolygons(bvh_v, bvh_t)
    rnd = random.Random(5); dirs = []
    while len(dirs) < 40:
        d = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))
        if 0.05 < d.length <= 1: dirs.append(d.normalized())
    aod = rig.get("ao", 0.4); ao = []
    for p, n in zip(allv, alln):
        n = n.normalized(); hit = 0; tot = 0
        for d in dirs:
            c = d.dot(n)
            if c <= 0.05: continue
            tot += c
            r = bvh.ray_cast(p + n * 0.004, d, aod)
            if r[0] is not None: hit += c * (1 - r[3] / aod) ** 0.5
        occ = hit / tot if tot else 0
        ao.append(max(0.35, 1 - occ * rig.get("aoK", 0.85)))
    # weights
    out_v = []
    for p, n, ci, (bone, cand), a in zip(allv, alln, allc, alle, ao):
        if bone:
            b0 = b1 = names.index(bone); w = 1.0
        else:
            ds = sorted((_seg_dist(p, *segs[names.index(c)]), names.index(c)) for c in cand)
            b0 = ds[0][1]; b1 = b0; w = 1.0
            if len(ds) > 1 and (ds[0][1], ds[1][1]) in pairs:
                t = (ds[1][0] - ds[0][0]) / blend
                if t < 1:
                    s = t * t * (3 - 2 * t); w = 0.5 + 0.5 * s; b1 = ds[1][1]
        l0 = Mi[b0] @ p; l1 = Mi[b1] @ p
        nl = (Mi[b0].to_3x3() @ n); nl = nl.normalized() if nl.length else nl
        out_v.append({"p0": list(l0), "p1": list(l1), "n": list(nl), "c": ci, "b": [b0, b1], "w": w, "ao": a})
    paly = [None] * len(pal)
    for k, i in pal.items(): paly[i] = list(k)
    json.dump({"bones": names, "pal": paly, "v": out_v, "t": tris}, open(path, "w"))
    print("EXPORT", path, "verts", len(out_v), "tris", len(tris), stats)

# ---------- preview ----------
def preview(path, rig_bones=None, views=((0.6, 0.25), (3.3, 0.2)), size=(640, 360), dist=3.2, target=(0, 1, 0), fov=0.6):
    """Cycles render from a few directions (game coordinates: Y up)."""
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.device = 'CPU'
    s.render.resolution_x, s.render.resolution_y = size
    s.render.film_transparent = False
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.22, 0.28, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    for o in OBJS:
        for p in o.data.polygons: p.use_smooth = o.get("sharp", 0) != 0
    if "sun" not in bpy.data.objects:
        l = bpy.data.lights.new("sun", 'SUN'); l.energy = 3.0; lo = bpy.data.objects.new("sun", l); s.collection.objects.link(lo)
        lo.rotation_euler = (math.radians(-50), math.radians(-30), 0)
        l2 = bpy.data.lights.new("rim", 'SUN'); l2.energy = 1.2; l2o = bpy.data.objects.new("rim", l2); s.collection.objects.link(l2o)
        l2o.rotation_euler = (math.radians(-120), math.radians(150), 0)
    cam = bpy.data.cameras.new("cam"); cam.angle = fov; co = bpy.data.objects.new("cam", cam); s.collection.objects.link(co); s.camera = co
    tgt = V(*target); files = []
    for i, (yaw, pitch) in enumerate(views):
        eye = tgt + V(math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch)) * dist
        co.location = eye
        f = (tgt - eye).normalized(); up = V(0, 1, 0); r = f.cross(up).normalized(); u = r.cross(f)
        co.matrix_world = Matrix((r, u, -f)).transposed().to_4x4() @ Matrix() if False else (Matrix.Translation(eye) @ Matrix((r, u, -f)).transposed().to_4x4())
        fn = path.replace(".png", "_%d.png" % i); s.render.filepath = fn
        bpy.ops.render.render(write_still=True); files.append(fn)
    return files
