"""The shared 3D kit: numpy meshes, materials, text, the ship, the compositor."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Quaternion

FPS = 24
AMBER = (1.0, 0.36, 0.07); ICE = (0.16, 0.5, 1.0); CORAL = (1.0, 0.13, 0.08); GOLD = (1.0, 0.5, 0.05)
GREEN = (0.06, 1.0, 0.25); VIOLET = (0.5, 0.25, 1.0); WHITE = (1, 0.93, 0.85)


# ---------- small maths
def sm(a, b, t):
    x = min(1, max(0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def vl(a, b, k): return Vector(a).lerp(Vector(b), k)
def path(keys, t):
    """Smooth path through [(time, vector)]."""
    ts = [k[0] for k in keys]; ps = [Vector(k[1]) for k in keys]
    if t <= ts[0]: return ps[0].copy()
    if t >= ts[-1]: return ps[-1].copy()
    i = max(j for j in range(len(ts)) if ts[j] <= t)
    h = ts[i + 1] - ts[i]; u = (t - ts[i]) / h
    def tan(j):
        if j == 0 or j == len(ts) - 1 or (ps[j] - ps[j - 1]).length < 1e-4 or (ps[j + 1] - ps[j]).length < 1e-4: return Vector((0, 0, 0))     # ends and holds stand still
        return (ps[j + 1] - ps[j - 1]) / (ts[j + 1] - ts[j - 1])
    a, b = tan(i) * h, tan(i + 1) * h
    return (2*u**3 - 3*u**2 + 1) * ps[i] + (u**3 - 2*u**2 + u) * a + (-2*u**3 + 3*u**2) * ps[i + 1] + (u**3 - u**2) * b

_r = np.random.default_rng(5); _perm = np.concatenate([_r.permutation(256)] * 3)
_g = _r.normal(size=(256, 3)); _g /= np.linalg.norm(_g, axis=1)[:, None]
def perlin(p):
    p = np.asarray(p, float); i = np.floor(p).astype(int); f = p - i; i &= 255
    u = f * f * f * (f * (f * 6 - 15) + 10); out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = _perm[_perm[_perm[i[:, 0] + dx] + i[:, 1] + dy] + i[:, 2] + dz]
                d = (_g[h] * (f - [dx, dy, dz])).sum(1)
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                out = out + w * d
    return out * 1.6


# ---------- meshes
def link(o):
    bpy.context.collection.objects.link(o); return o

def tri_mesh(name, v, tris, mat=None, attrs=None, uv=None, smooth=False):
    v = np.asarray(v, np.float32); tris = np.asarray(tris, np.int32); m = bpy.data.meshes.new(name)
    m.vertices.add(len(v)); m.vertices.foreach_set('co', v.ravel())
    m.loops.add(tris.size); m.loops.foreach_set('vertex_index', tris.ravel())
    m.polygons.add(len(tris)); m.polygons.foreach_set('loop_start', np.arange(0, tris.size, 3, dtype=np.int32))
    if smooth: m.polygons.foreach_set('use_smooth', np.ones(len(tris), bool))
    m.update(calc_edges=True)
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1: m.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', a)
        else: m.attributes.new(k, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', a.ravel())
    if uv is not None:
        m.uv_layers.new(name='UV').data.foreach_set('uv', np.asarray(uv, np.float32)[tris.ravel()].ravel())
    if mat: m.materials.append(mat)
    return link(bpy.data.objects.new(name, m))

def ico(sub):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1)
    r = np.array([x.co[:] for x in b.verts]), np.array([[x.index for x in f.verts] for f in b.faces]); b.free(); return r

def scatter(name, pos, size, mat, attrs=None, base=None, sub=1):
    """Copy one small shape to many places in a single mesh. attrs: one value (or vector) per copy."""
    bv, bt = base or ico(sub); pos = np.asarray(pos, float); n = len(pos)
    v = (bv[None] * np.broadcast_to(np.asarray(size, float).reshape(-1, 1, 1), (n, 1, 1)) + pos[:, None]).reshape(-1, 3)
    t = (bt[None] + (np.arange(n) * len(bv))[:, None, None]).reshape(-1, 3)
    return tri_mesh(name, v, t, mat, {k: np.repeat(np.asarray(a), len(bv), axis=0) for k, a in (attrs or {}).items()}, smooth=True)

def prim(kind, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), bevel=0, parent=None, smooth=True, **kw):
    getattr(bpy.ops.mesh, 'primitive_%s_add' % kind)(location=loc, rotation=rot, **kw)
    o = bpy.context.object; o.scale = scale
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'; b.harden_normals = True
    elif kind in ('cube', 'cylinder') and smooth:
        for p in o.data.polygons: p.use_smooth = kind == 'cylinder' and len(p.vertices) == 4
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None)); o.location = loc
    if parent: o.parent = parent
    return o


# ---------- materials
def node(nt, kind, ins=None, **props):
    n = nt.nodes.new(kind)
    for k, v in props.items(): setattr(n, k, v)
    for k, v in (ins or {}).items():
        s = n.inputs[k]
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, s)
        elif s.type == 'RGBA' and len(v) == 3: s.default_value = (*v, 1)
        else: s.default_value = v
    return n
def mth(nt, op, a, b=None, c=None, clamp=False):
    ins = {0: a}
    if b is not None: ins[1] = b
    if c is not None: ins[2] = c
    return node(nt, 'ShaderNodeMath', ins, operation=op, use_clamp=clamp).outputs[0]
def ramp(nt, x, a, b):
    return node(nt, 'ShaderNodeMapRange', {0: x, 1: a, 2: b, 3: 0.0, 4: 1.0}, interpolation_type='SMOOTHSTEP').outputs[0]
def attr(nt, name): return node(nt, 'ShaderNodeAttribute', attribute_name=name)
def fac(nt, name): return attr(nt, name).outputs['Fac']
def value(nt, v=0.0, name=None):
    n = nt.nodes.new('ShaderNodeValue'); n.outputs[0].default_value = v
    if name: n.name = name
    return n.outputs[0]
def mix(nt, k, a, b):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'
    for i, v in ((0, k), (6, a), (7, b)):
        s = n.inputs[i]
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, s)
        else: s.default_value = v if i == 0 else (*v, 1)
    return n.outputs[2]
def new_mat(name):
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    m.node_tree.nodes.clear(); return m, m.node_tree
def out(nt, sh): node(nt, 'ShaderNodeOutputMaterial', {0: sh})
def dist(nt): return node(nt, 'ShaderNodeCameraData').outputs['View Distance']
def fogk(nt, a, b): return mth(nt, 'SUBTRACT', 1.0, ramp(nt, dist(nt), a, b))
def emission(nt, c, p): return node(nt, 'ShaderNodeEmission', {0: c, 1: p}).outputs[0]
def see_through(m, nt, c, p):
    out(nt, node(nt, 'ShaderNodeAddShader', {0: emission(nt, c, p), 1: node(nt, 'ShaderNodeBsdfTransparent').outputs[0]}).outputs[0])
    m.surface_render_method = 'BLENDED'; return m

def pbr(name, color, rough=0.4, metal=0.0, coat=0.0, emit=None, power=0.0):
    m, nt = new_mat(name)
    ins = {'Base Color': color, 'Roughness': rough, 'Metallic': metal, 'Coat Weight': coat, 'Coat Roughness': 0.08}
    if emit: ins['Emission Color'] = emit; ins['Emission Strength'] = power
    out(nt, node(nt, 'ShaderNodeBsdfPrincipled', ins).outputs[0]); return m

def glow(name, color, power=1.0, fog=None):
    """A light-giving surface; its brightness can be animated through sock(m)."""
    m, nt = new_mat(name); p = value(nt, power, 'power')
    if fog: p = mth(nt, 'MULTIPLY', p, fogk(nt, *fog))
    out(nt, emission(nt, color, p)); return m

def ghost(name, color, power=1.0, axis='Z', falloff=1.5, rim=False):
    """See-through light: a beam that fades along its own length, or a shell that shines at its rim."""
    m, nt = new_mat(name); p = value(nt, power, 'power')
    if rim:
        k = mth(nt, 'POWER', node(nt, 'ShaderNodeLayerWeight', {0: 0.35}).outputs['Facing'], 2.0)
    else:
        g = node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeTexCoord').outputs['Generated']}).outputs[axis]
        k = mth(nt, 'POWER', mth(nt, 'SUBTRACT', 1.0, g, clamp=True), falloff)
        f = node(nt, 'ShaderNodeLayerWeight', {0: 0.5}).outputs['Facing']
        k = mth(nt, 'MULTIPLY', k, mth(nt, 'POWER', mth(nt, 'SUBTRACT', 1.0, f), 1.5))
    return see_through(m, nt, color, mth(nt, 'MULTIPLY', k, p))

def lit(name, color, dark=0.10, rough=0.25, gain=1.0):
    """A solid coloured thing that can be switched on: 'power' 0 = asleep, 1 = lit."""
    m, nt = new_mat(name); p = value(nt, 0.0, 'power')
    c = mix(nt, p, tuple(x * dark + 0.02 for x in color), color)
    f = node(nt, 'ShaderNodeLayerWeight', {0: 0.4}).outputs['Facing']
    e = mth(nt, 'MULTIPLY', p, mth(nt, 'ADD', 0.10 * gain, mth(nt, 'MULTIPLY', f, 1.0 * gain)))
    out(nt, node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': rough, 'Metallic': 0.3, 'Coat Weight': 0.6,
        'Emission Color': color, 'Emission Strength': e}).outputs[0]); return m

def sign(name, color, gain=2.0):
    """Lettering made of light: bright on its face, darker on its sides. 'power' 0 = black, 1 = lit."""
    m, nt = new_mat(name); p = value(nt, 0.0, 'power'); f = node(nt, 'ShaderNodeLayerWeight', {0: 0.5}).outputs['Facing']
    out(nt, emission(nt, color, mth(nt, 'MULTIPLY', p, mth(nt, 'MULTIPLY', gain, mth(nt, 'SUBTRACT', 1.0, mth(nt, 'MULTIPLY', ramp(nt, f, 0.35, 0.8), 0.86)))))); return m

def sock(m, name='power'): return m.node_tree.nodes[name].outputs[0]


# ---------- animation: everything is worked out per frame and keyed
class Film:
    def __init__(self, f0, f1): self.f0, self.f1 = f0, f1; self.jobs = []
    def do(self, fn): self.jobs.append(fn)
    def key(self, s, fn):
        def j(t, f): s.default_value = fn(t); s.keyframe_insert('default_value', frame=f)
        self.jobs.append(j)
    def bake(self, only=None):
        fs = range(self.f0 - 1, self.f1 + 2)
        if only: fs = sorted({g for f in only for g in (f - 1, f, f + 1)})
        for f in fs:
            for j in self.jobs: j(f / FPS, f)

def put(o, f, loc=None, look=None, quat=None, track=('-Z', 'Y'), roll=0, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if look is not None: quat = (Vector(look) - Vector(loc)).to_track_quat(*track)
    if quat is not None:
        if roll: quat = quat @ Quaternion((0, 0, 1) if track[0] == '-Z' else (0, 1, 0), roll)
        o.rotation_mode = 'QUATERNION'
        if o.rotation_quaternion.dot(quat) < 0: quat = -quat
        o.rotation_quaternion = quat; o.keyframe_insert('rotation_quaternion', frame=f)
    if scale is not None: o.scale = scale if hasattr(scale, '__len__') else (scale,) * 3; o.keyframe_insert('scale', frame=f)


# ---------- words
FONT = {}
def font(name):
    if name not in FONT: FONT[name] = bpy.data.fonts.load('C:/Windows/Fonts/%s.ttf' % name)
    return FONT[name]
def text(s, size, mat, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), extrude=0.03, align='CENTER', face='bahnschrift', bold=0.0, parent=None, spacing=1.0):
    c = bpy.data.curves.new('text', 'FONT'); c.body = s; c.font = font(face); c.size = size; c.extrude = extrude * size
    c.offset = bold * size; c.align_x = align; c.align_y = 'CENTER'; c.space_character = spacing; c.resolution_u = 6
    o = link(bpy.data.objects.new('text ' + s, c)); o.location = loc; o.rotation_euler = rot
    if mat: c.materials.append(mat)
    if parent: o.parent = parent
    return o
def text_tris(s, face='bahnschrift', extrude=0.04, res=2):
    o = text(s, 1, None, rot=(0, 0, 0), extrude=extrude, face=face); o.data.resolution_u = res; bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.calc_loop_triangles()
    v = np.array([x.co[:] for x in m.vertices]); t = np.array([x.vertices[:] for x in m.loop_triangles]); bpy.data.objects.remove(o)
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), t     # stood up, facing -Y


# ---------- outlines of the two states (longitude, latitude)
TEXAS = [(-106.5,31.75),(-106.6,32.0),(-103.06,32.0),(-103.04,36.5),(-100.0,36.5),(-100.0,34.56),(-99.2,34.3),(-98.1,34.1),(-97.2,33.85),(-96.5,33.8),(-95.2,33.9),(-94.48,33.64),(-94.04,33.55),(-94.04,31.99),(-93.82,31.6),(-93.55,31.18),(-93.7,30.6),(-93.7,30.1),(-93.84,29.7),(-94.7,29.4),(-95.1,29.1),(-95.9,28.6),(-96.9,28.1),(-97.2,27.6),(-97.4,27.0),(-97.2,26.0),(-97.6,25.9),(-98.2,26.05),(-99.1,26.4),(-99.45,27.0),(-99.5,27.5),(-100.3,28.3),(-100.65,29.1),(-101.4,29.77),(-102.3,29.88),(-102.7,29.7),(-103.15,28.98),(-104.0,29.3),(-104.5,29.65),(-104.9,30.6),(-106.0,31.4)]
CALIFORNIA = [(-124.2,42.0),(-120.0,42.0),(-120.0,39.0),(-114.63,35.0),(-114.14,34.3),(-114.43,34.1),(-114.5,33.4),(-114.72,32.72),(-117.12,32.53),(-117.3,33.05),(-118.0,33.65),(-118.4,33.75),(-118.5,34.03),(-119.2,34.15),(-119.6,34.42),(-120.5,34.45),(-120.65,34.6),(-120.65,35.15),(-121.3,35.7),(-121.9,36.6),(-121.8,36.85),(-122.4,37.2),(-122.5,37.8),(-123.0,38.0),(-123.7,38.9),(-123.8,39.6),(-124.35,40.3),(-124.1,41.0)]
def outline(pts, size=2.0):
    p = np.array(pts, float); p[:, 0] *= math.cos(math.radians(p[:, 1].mean()))
    p -= (p.max(0) + p.min(0)) / 2; return p * size / np.ptp(p, axis=0).max()
def state(pts, size, mat, depth=0.22, parent=None):
    c = bpy.data.curves.new('state', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth; c.bevel_depth = 0.02 * size; c.bevel_resolution = 2
    s = c.splines.new('POLY'); p = outline(pts, size); s.points.add(len(p) - 1)
    for q, a in zip(s.points, p): q.co = (*a, 0, 1)
    s.use_cyclic_u = True; o = link(bpy.data.objects.new('state', c))
    o.rotation_euler = (math.pi / 2, 0, 0)
    if mat: c.materials.append(mat)
    if parent: o.parent = parent
    return o


# ---------- the ship "Lens": nose +Y, up +Z, about 2.6 long
def ship(lights=True):
    r = empty('ship'); P = dict(parent=r); HALF = math.pi / 2
    white = pbr('hull', (0.78, 0.76, 0.72), 0.32, 0.0, 0.7); dark = pbr('under', (0.035, 0.045, 0.06), 0.4, 0.8)
    orange = pbr('orange', (0.95, 0.19, 0.02), 0.35, 0.0, 0.7); glass = pbr('glass', (0.01, 0.02, 0.035), 0.05, 0.0, 1.0, (1.0, 0.45, 0.15), 0.12)
    warm = glow('window', (1.0, 0.6, 0.25), 7); jet = glow('jet', (0.2, 0.65, 1.0), 14); red = glow('beacon', (1, 0.05, 0.02), 18); lens = glow('lens', GOLD, 5)
    ball = dict(segments=64, ring_count=32); small = dict(segments=12, ring_count=8)
    prim('uv_sphere', white, (0, 0, 0), scale=(0.6, 1.2, 0.46), **ball, **P)
    prim('uv_sphere', dark, (0, -0.02, -0.07), scale=(0.585, 1.15, 0.44), **ball, **P)
    prim('uv_sphere', glass, (0, 0.42, 0.2), scale=(0.4, 0.62, 0.34), **ball, **P)
    prim('torus', white, (0, 0.42, 0.24), scale=(0.41, 0.64, 0.5), major_radius=1, minor_radius=0.05, major_segments=64, **P)
    for y, w, m in ((-0.42, 0.95, orange), (-0.58, 0.885, dark)):
        prim('torus', m, (0, y, 0), (HALF, 0, 0), (0.6 * w, 0.46 * w, 1), major_radius=1.0, minor_radius=0.035, major_segments=64, **P)
    prim('torus', dark, (0, 1.13, -0.02), (HALF, 0, 0), major_radius=0.2, minor_radius=0.06, major_segments=40, **P)
    prim('uv_sphere', lens, (0, 1.12, -0.02), scale=(0.16, 0.09, 0.16), **P)
    for s in (-1, 1):
        x = 0.98 * s
        prim('cube', white, (0.66 * s, -0.42, 0.0), (0, 0.18 * s, 0.25 * s), (0.34, 0.26, 0.035), 0.02, size=2, **P)
        prim('cube', orange, (0.62 * s, -0.30, 0.012), (0, 0.18 * s, 0.25 * s), (0.30, 0.035, 0.04), 0.01, size=2, **P)
        prim('uv_sphere', white, (x, -0.42, -0.03), scale=(0.23, 0.66, 0.23), **P)
        prim('cylinder', dark, (x, -0.92, -0.03), (HALF, 0, 0), radius=0.19, depth=0.34, vertices=40, bevel=0.03, **P)
        prim('torus', orange, (x, -0.12, -0.03), (HALF, 0, 0), major_radius=0.212, minor_radius=0.02, major_segments=40, **P)
        prim('cylinder', jet, (x, -1.085, -0.03), (HALF, 0, 0), radius=0.145, depth=0.02, vertices=40, **P)
        for k in range(4): prim('uv_sphere', warm, (0.565 * s * (1 - 0.0175 * k * k), 0.12 - k * 0.15, 0.13), scale=(0.03, 0.042, 0.042), **small, **P)
        prim('cube', orange, (x, -0.62, 0.3), (0.5, 0, 0), (0.018, 0.17, 0.16), 0.012, size=2, **P)
    prim('cube', orange, (0, -0.86, 0.47), (0.55, 0, 0), (0.025, 0.24, 0.26), 0.02, size=2, **P)
    prim('cylinder', dark, (0, -1.1, 0.02), (HALF, 0, 0), radius=0.24, depth=0.22, vertices=48, bevel=0.03, **P)
    prim('cylinder', jet, (0, -1.22, 0.02), (HALF, 0, 0), radius=0.17, depth=0.02, vertices=40, **P)
    prim('cylinder', dark, (0.2, -0.45, 0.6), radius=0.009, depth=0.5, vertices=8, **P)
    prim('uv_sphere', red, (0.2, -0.45, 0.86), scale=(0.028,) * 3, **small, **P)
    plume = ghost('plume', (0.12, 0.45, 1.0), 2.2, 'Z', 2.2)
    for x, z, k in ((-0.98, -0.03, 1), (0.98, -0.03, 1), (0, 0.02, 1.15)):
        prim('cone', plume, (x, -1.1 - 0.75 * k, z), (HALF, 0, 0), vertices=40, radius1=0.135 * k, radius2=0.02, depth=1.5 * k, end_fill_type='NOTHING', **P)
    if lights:      # its own soft lights, so that it always reads against the dark
        for loc, e, c in (((0, -3.2, 2.2), 45, (1, 0.9, 0.8)), ((2.6, 0.5, 1.6), 30, (0.6, 0.8, 1)), ((-2.6, -1, -0.6), 25, (1, 0.55, 0.3))):
            o = lamp('POINT', loc, e, c, 0.8, parent=r, shadow=False); o.data.use_custom_distance = True; o.data.cutoff_distance = 5
    return r


# ---------- the place
def lamp(kind, loc, energy, color=(1, 1, 1), size=1.0, look=None, angle=None, parent=None, shadow=True, shine=1.0):
    l = bpy.data.lights.new(kind, kind); l.specular_factor = shine; l.energy = energy; l.color = color; l.use_shadow = shadow
    if kind == 'AREA': l.size = size
    elif kind == 'SUN': l.angle = 0.02
    else: l.shadow_soft_size = size
    if kind == 'SPOT' and angle: l.spot_size = angle; l.spot_blend = 0.6
    o = link(bpy.data.objects.new(kind, l)); o.location = loc
    if look is not None: o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if parent: o.parent = parent
    return o

def world(space=True, base=(0.0015, 0.003, 0.008)):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w
    if not w.node_tree: w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); n = node(nt, 'ShaderNodeRGB'); n.outputs[0].default_value = (*base, 1); c = n.outputs[0]
    if space:
        co = node(nt, 'ShaderNodeTexCoord').outputs['Generated']
        a = node(nt, 'ShaderNodeTexNoise', {0: co, 'Scale': 1.7, 'Detail': 9, 'Roughness': 0.62, 'Distortion': 0.8}).outputs[0]
        b = node(nt, 'ShaderNodeTexNoise', {0: co, 'Scale': 2.9, 'Detail': 8, 'Roughness': 0.6, 'Distortion': 1.4}).outputs[0]
        c = mix(nt, ramp(nt, a, 0.47, 0.82), base, (0.012, 0.055, 0.085)); c = mix(nt, mth(nt, 'MULTIPLY', ramp(nt, b, 0.52, 0.85), 0.8), c, (0.11, 0.03, 0.012))
    node(nt, 'ShaderNodeOutputWorld', {0: node(nt, 'ShaderNodeBackground', {0: c, 1: 1.0}).outputs[0]})

def stars(n=3500, r=2500, seed=2):
    g = np.random.default_rng(seed); p = g.normal(size=(n, 3)); p /= np.linalg.norm(p, axis=1)[:, None]
    b = np.minimum(g.pareto(1.6, n) * 0.35 + 0.15, 9); m, nt = new_mat('stars')
    out(nt, emission(nt, mix(nt, fac(nt, 'tint'), (0.6, 0.78, 1), (1, 0.72, 0.45)), mth(nt, 'MULTIPLY', fac(nt, 'b'), 2.2)))
    return scatter('stars', p * r, 0.55 + 0.35 * np.minimum(b, 3), m, dict(b=b, tint=g.random(n)))

def windows(name='edge', scale=(1.0, 1.0), fog=None, warm=AMBER, cool=ICE, fill=0.45, power=3.0, body=(0.03, 0.035, 0.045)):
    """Dark metal with rows of tiny lit windows, laid out along the UVs (v = 0 means no windows)."""
    m, nt = new_mat(name); uv = node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeUVMap').outputs[0]})
    u = mth(nt, 'MULTIPLY', uv.outputs[0], scale[0]); v = mth(nt, 'MULTIPLY', uv.outputs[1], scale[1])
    cell = node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'FLOOR', u), 1: mth(nt, 'FLOOR', v)}).outputs[0]
    rn = node(nt, 'ShaderNodeTexWhiteNoise', {0: cell}, noise_dimensions='3D'); fu, fv = mth(nt, 'FRACT', u), mth(nt, 'FRACT', v)
    def box(f, a): return mth(nt, 'MULTIPLY', mth(nt, 'GREATER_THAN', f, a), mth(nt, 'LESS_THAN', f, 1 - a))
    on = mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', box(fu, 0.14), box(fv, 0.28)), mth(nt, 'MULTIPLY', mth(nt, 'LESS_THAN', rn.outputs[0], fill), mth(nt, 'GREATER_THAN', uv.outputs[1], 0.001)))
    hue = node(nt, 'ShaderNodeSeparateColor', {0: rn.outputs[1]}); c = mix(nt, mth(nt, 'GREATER_THAN', hue.outputs[0], 0.72), warm, cool)
    p = mth(nt, 'MULTIPLY', on, mth(nt, 'MULTIPLY', mth(nt, 'POWER', hue.outputs[1], 2.0), power))
    if fog: p = mth(nt, 'MULTIPLY', p, fogk(nt, *fog))
    out(nt, node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': body, 'Metallic': 0.85, 'Roughness': 0.42, 'Emission Color': c, 'Emission Strength': p}).outputs[0]); return m

def scene_setup(samples, percent, bloom=0.55, exposure=0.0, ray=False, blur=True):
    s = bpy.context.scene; r = s.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, percent
    r.fps = FPS; e = s.eevee; e.taa_render_samples = samples; e.use_raytracing = ray; e.use_fast_gi = False
    if ray: e.ray_tracing_options.resolution_scale = '2'
    r.use_motion_blur = blur; r.motion_blur_shutter = 0.45; e.motion_blur_steps = 1
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = 'AgX - Medium High Contrast'
    except Exception as x: print('look:', x)
    s.view_settings.exposure = exposure
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 15
    g = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    gl = node(g, 'CompositorNodeGlare', {'Image': g.nodes.new('CompositorNodeRLayers').outputs[0], 'Type': 'Bloom', 'Quality': 'High', 'Threshold': 0.8,
        'Smoothness': 0.5, 'Strength': bloom, 'Size': 0.62, 'Maximum': 14.0, 'Clamp': True})
    ld = node(g, 'CompositorNodeLensdist', {'Image': gl.outputs[0], 'Dispersion': 0.006, 'Fit': True})
    g.links.new(ld.outputs[0], g.nodes.new('NodeGroupOutput').inputs[0]); s.compositing_node_group = g; r.compositor_device = 'GPU'
    c = bpy.data.cameras.new('cam'); c.clip_end = 6000; c.clip_start = 0.05; c.lens = 35; o = link(bpy.data.objects.new('cam', c)); s.camera = o
    return o
