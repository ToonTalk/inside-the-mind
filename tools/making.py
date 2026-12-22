"""Shots 12 to 19: how the film was made. Everything shown is real: the code, the parts, the early mistakes, the frames."""
import math, os, glob
import bpy
import numpy as np
from mathutils import Vector, Quaternion
from kit import *
from scenes import *
from why import loudness, pop
import timing as T
word = T.word; MADE = os.path.join(T.ROOT, 'making-of'); FRAMES = os.environ.get('FRAMES', os.path.join(T.ROOT, 'frames'))
CLAY = (0.62, 0.66, 0.72)


def studio(z=0.0, y0=-60):
    """A dark workshop with a blueprint grid on its floor."""
    world(False, (0.0016, 0.0042, 0.0115)); panels('floor', z, True, (240, 200), (22, 95), 0.0, 0.0, y0, (0.010, 0.018, 0.034), 0.32, 0.16)
    lamp('AREA', (-16, -18, 22), 3000, (0.66, 0.82, 1.0), 14, look=(0, 0, 0), shine=0.0); lamp('AREA', (18, 6, 16), 2000, (1.0, 0.66, 0.42), 10, look=(0, 0, 2), shine=0.0)

def picture(name, img, size, loc, sequence=None, back=False):
    """A real picture on a flat screen, shown with its own colors. sequence = (scene frame, picture number)."""
    im = bpy.data.images.load(img); im.colorspace_settings.name = 'AgX Base sRGB'; m, nt = new_mat(name); n = node(nt, 'ShaderNodeTexImage', {0: node(nt, 'ShaderNodeUVMap').outputs[0]}, extension='EXTEND'); n.image = im
    if sequence: im.source = 'SEQUENCE'; u = n.image_user; u.frame_start = sequence[0]; u.frame_duration = 100000; u.frame_offset = sequence[1] - 1; u.use_auto_refresh = True
    out(nt, emission(nt, n.outputs[0], value(nt, 1.0, 'power'))); w, h = size[0] / 2, size[1] / 2; k = -1 if back else 1
    o = tri_mesh(name, [(-w * k, 0, -h), (w * k, 0, -h), (w * k, 0, h), (-w * k, 0, h)], [(0, 1, 2), (0, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = loc; return o, m

def frame_of(size, loc, mat, parent=None, r=0.07):
    w, h = size[0] / 2 + r, size[1] / 2 + r
    for d, sc in (((0, 0, h), (w + r, r, r)), ((0, 0, -h), (w + r, r, r)), ((w, 0, 0), (r, r, h)), ((-w, 0, 0), (r, r, h))): prim('cube', mat, Vector(loc) + Vector(d), scale=sc, size=2, bevel=0.02, parent=parent)

def movie_camera(at, k=1.0, parent=None):
    """An old-fashioned film camera, made of the same simple shapes. It looks along +Y."""
    r = empty('camera', at, parent); r.scale = (k,) * 3; P = dict(parent=r); c = pbr('clay', CLAY, 0.45, 0, 0.3); d = pbr('dark clay', (0.05, 0.06, 0.08), 0.4, 0.4); l = pbr('glass', (0.02, 0.05, 0.1), 0.05, 0, 1.0)
    prim('cube', c, (0, 0, 0), scale=(0.42, 0.85, 0.55), size=2, bevel=0.07, **P); prim('cylinder', d, (0, 1.15, 0), (HALF, 0, 0), radius=0.30, depth=0.66, vertices=48, bevel=0.03, **P); prim('cylinder', c, (0, 1.5, 0), (HALF, 0, 0), radius=0.42, depth=0.22, vertices=48, bevel=0.03, **P)
    prim('cylinder', l, (0, 1.62, 0), (HALF, 0, 0), radius=0.33, depth=0.02, vertices=48, **P)
    for y, q in ((-0.42, 0.52), (0.52, 0.44)):
        prim('cylinder', c, (0, y, 0.58 + q), (0, HALF, 0), radius=q, depth=0.26, vertices=64, bevel=0.03, **P); prim('cylinder', d, (0, y, 0.58 + q), (0, HALF, 0), radius=q * 0.3, depth=0.32, vertices=32, **P)
        for i in range(3): a = i * 2.094 + y; prim('cylinder', d, (0, y + q * 0.62 * math.cos(a), 0.58 + q + q * 0.62 * math.sin(a)), (0, HALF, 0), radius=q * 0.17, depth=0.30, vertices=24, **P)
    for a in (0.5, 2.6, 4.71): v = Vector((0.55 * math.cos(a), 0.55 * math.sin(a), -1.9)); o = prim('cylinder', d, Vector((0, 0, -0.5)) + v / 2, radius=0.05, depth=v.length, vertices=16, **P); o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    return r

def label(film, words, at, on, off=1e9, size=0.8, color=(0.72, 0.86, 1.0), gain=2.0, **k):
    m = sign('label', color, gain); o = text(words, size, m, at, extrude=0.02, spacing=1.05, **k); film.key(sock(m), lambda t: 1 - sm(off, off + 0.3, t)); base = o.scale[0]
    film.do(lambda t, f: put(o, f, scale=0.0 if t < on or t > off + 0.3 else base * lerp(0.75, 1, sm(on, on + 0.22, t)))); return o

def fly(cam, film, cp, lk, lens=35, roll=None):
    film.do(lambda t, f: put(cam, f, path(cp, t), path(lk, t))); cam.data.lens = lens


# ================================================================== shot 12: behind the picture
def shot12(cam, film):
    t0, t1 = T.SHOT[12]; f0 = T.frames(12)[0]; w = lambda x, n=0: word('k1', x, n); studio(); S = Vector((0, 12, 9.4)); size = (16, 9); ct = t0 + 0.9
    a, ma = picture('last frame', os.path.join(FRAMES, 'f%04d.png' % (f0 - 1)), size, S); b, mb = picture('film', os.path.join(FRAMES, 'f0100.png'), size, S + Vector((0, 0.02, 0)), (round(ct * FPS), 60))
    film.do(lambda t, f: put(a, f, S if t < ct + 0.02 else S - UP * 200)); body = pbr('screen', (0.03, 0.04, 0.06), 0.3, 0.7); prim('cube', body, S + Vector((0, 0.35, 0)), scale=(8.35, 0.25, 4.85), size=2, bevel=0.1)
    for x in (-5.5, 5.5): prim('cylinder', body, (x, 12.5, 2.4), radius=0.16, depth=5.2, vertices=24)
    lamp('AREA', S - Vector((0, 1.0, 0)), 700, (1.0, 0.7, 0.45), 9, look=S - Vector((0, 12, 6)), shadow=False)
    title = sign('making', (0.80, 0.90, 1.0), 2.6); o = text('THE MAKING OF', 1.05, title, (0, 0, -10), (0, 0, 0), spacing=1.16, parent=cam); film.key(sock(title), lambda t: sm(t0 + 0.95, t0 + 1.2, t) - sm(t0 + 3.3, t0 + 3.7, t))
    film.do(lambda t, f, o=o: put(o, f, scale=0.0 if t < t0 + 0.95 or t > t0 + 3.7 else lerp(0.9, 1, sm(t0 + 0.95, t0 + 1.5, t))))
    cue = dict(code=w('claude') - 0.05, idea=w('person') - 0.05, voice=w('voice')); N = {}
    for k, at, c, nm, who in (('idea', (-7.2, 1.5, 0), GOLD, 'THE IDEA', 'a person'), ('code', (0, 0, 0), CORAL, 'THE CODE', 'Claude, an AI'), ('voice', (7.2, 1.5, 0), ICE, 'THE VOICE', 'OpenAI')):
        at = Vector(at); N[k] = Node(at, c, nm, film, cue[k], size=0.85); label(film, who, at + UP * 5.0, cue[k] + 0.05, size=0.82, color=tuple(0.5 * x + 0.5 for x in c))
    # a light bulb, a pair of brackets, and bars that move with the voice you are hearing
    m = N['idea'].mat; i = N['idea'].icon; prim('uv_sphere', m, (0, 0, 0.25), scale=(0.72, 0.72, 0.78), segments=48, ring_count=24, parent=i); prim('cylinder', m, (0, 0, -0.55), radius=0.36, depth=0.4, vertices=32, bevel=0.05, parent=i); base = pbr('base', (0.2, 0.22, 0.26), 0.3, 0.9)
    for z in (-0.82, -0.96, -1.10): prim('torus', base, (0, 0, z), major_radius=0.31, minor_radius=0.06, parent=i)
    text('{ }', 2.4, N['code'].mat, (0, 0, 0.1), extrude=0.10, spacing=0.9, parent=N['code'].icon); say = loudness('k1')
    for j in range(9):
        o = prim('cube', N['voice'].mat, ((j - 4) * 0.30, 0, 0), size=1, bevel=0.03, parent=N['voice'].icon)
        film.do(lambda t, f, o=o, j=j: put(o, f, scale=(0.19, 0.19, 0.18 + 2.1 * say(t - 0.035 * abs(j - 4)) * (0.55 + 0.45 * math.cos((j - 4) * 0.62 + 7 * math.sin(j * 9.1 + t * 5) * 0.12)))))
    d = size[0] * cam.data.lens / cam.data.sensor_width * 0.985; near = S - Vector((0, d * 35 / cam.data.lens, 0))
    fly(cam, film, [(t0, near), (t0 + 0.35, near), (t0 + 3.6, (0, -20.0, 6.6)), (t1, (0.6, -21.0, 6.2))], [(t0, S), (t0 + 0.35, S), (t0 + 3.6, (0, 8, 5.0)), (t1, (0, 8, 4.9))])


# ================================================================== shot 13: code goes in, pictures come out
def shot13(cam, film):
    t0, t1 = T.SHOT[13]; w = lambda x, n=0: word('k2', x, n); studio(); go_, bl, pic = w('i'), w('blender'), w('turned'); Z = 3.9
    # no camera
    hub = empty('hub', (-17, -9, 3.6)); movie_camera((0, 0, 0), 1.0, hub).rotation_euler = (0, 0, 2.4); no = lit('no', (1.0, 0.10, 0.05), 0.1, 0.3, 1.2); film.key(sock(no), lambda t: 1.0)
    ring = empty('no', (0, -1.7, 0.1), hub); prim('torus', no, (0, 0, 0), (HALF, 0, 0), major_radius=1.75, minor_radius=0.12, major_segments=96, parent=ring); prim('cylinder', no, (0, 0, 0), (0, 0.785, 0), radius=0.11, depth=3.45, vertices=24, parent=ring); pop(film, ring, w('no') - 0.05, 0.4)
    film.do(lambda t, f: (put(hub, f, Vector((-17, -9, 3.6 - 9 * sm(go_ - 0.35, go_ + 0.35, t) ** 2)))))
    # the machine
    body = pbr('machine', (0.10, 0.12, 0.16), 0.32, 0.6, 0.5); trim = lit('trim', GOLD, 0.1, 0.3, 1.6); prim('cube', body, (0, 6, Z), scale=(2.3, 1.7, 3.1), size=2, bevel=0.35); film.key(sock(trim), lambda t: 0.25 + 0.75 * sm(bl - 0.1, bl + 0.15, t))
    for z in (-2.45, 2.45): prim('cube', trim, (0, 4.27, Z + z), scale=(1.8, 0.05, 0.06), size=2, bevel=0.02)
    for x in (-2.3, 2.3): prim('cube', trim, (x, 6, Z), scale=(0.05, 0.35, 2.55), size=2, bevel=0.02)
    nm = sign('blender', (1.0, 0.82, 0.5), 2.6); text('BLENDER', 0.92, nm, (0, 4.24, Z + 1.35), extrude=0.03, spacing=1.05); film.key(sock(nm), lambda t: 0.06 + 0.94 * sm(bl - 0.05, bl + 0.12, t))
    wheel = empty('wheel', (0, 4.2, Z - 0.75)); prim('torus', trim, (0, 0, 0), (HALF, 0, 0), major_radius=1.0, minor_radius=0.10, major_segments=64, parent=wheel)
    for i in range(8): a = i / 8 * 2 * math.pi; prim('cube', trim, (1.14 * math.cos(a), 0, 1.14 * math.sin(a)), (0, -a, 0), (0.14, 0.08, 0.13), 0.02, size=2, parent=wheel)
    def turn(t, f): wheel.rotation_euler = (0, 1.3 * (t - go_) + 2.0 * max(0, t - bl), 0); wheel.keyframe_insert('rotation_euler', frame=f)
    film.do(turn)
    # the real code of this film, running in from the left
    im = bpy.data.images.load(os.path.join(MADE, 'code.png')); m, nt = new_mat('code'); off = value(nt, 0, 'off'); pw = value(nt, 1, 'power'); uv = node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeUVMap').outputs[0]}); tx = node(nt, 'ShaderNodeTexImage', {0: node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'SUBTRACT', uv.outputs[0], off), 1: uv.outputs[1]}).outputs[0]}, extension='REPEAT'); tx.image = im
    out(nt, emission(nt, tx.outputs[0], mth(nt, 'MULTIPLY', pw, 2.6))); hgt = 5.0; wid = 26.0; part = wid / (hgt * im.size[0] / im.size[1]); tri_mesh('code', [(-wid, 6, Z - hgt / 2), (0, 6, Z - hgt / 2), (0, 6, Z + hgt / 2), (-wid, 6, Z + hgt / 2)], [(0, 1, 2), (0, 2, 3)], m, uv=[(0, 0), (part, 0), (part, 1), (0, 1)])
    film.key(sock(m, 'off'), lambda t: 0.028 * (t - t0) + 0.35); film.key(sock(m), lambda t: sm(go_ - 0.3, go_ + 0.3, t))
    n = sum(1 for f in glob.glob(os.path.join(T.ROOT, 'tools', '*.py')) for l in open(f, encoding='utf-8') if l.strip()); label(film, '{:,}+ lines of code'.format(n // 100 * 100), (-7.6, 5.6, Z + 3.35), w('thousand') - 0.05, size=0.95)
    # pictures from the film, coming out on the right
    for i, k in enumerate((60, 300, 560, 860, 1130, 2060, 2540)):
        o, pm = picture('out %d' % i, os.path.join(FRAMES, 'f%04d.png' % k), (3.6, 2.025), (0, 6, Z)); born = bl + 0.1 + i * 0.95; edge = pbr('edge', (0.5, 0.55, 0.62), 0.3, 0.5); frame_of((3.6, 2.025), (0, 0, 0), edge, o, 0.05)
        film.do(lambda t, f, o=o, b=born: put(o, f, Vector((max(0, t - b) * 6.9, 6 - 0.02 * max(0, t - b), Z)), scale=0.0 if t < b else lerp(0.98, 1.72, sm(2.8, 7.2, max(0, t - b) * 6.9))))
    fly(cam, film, [(t0, (-16.5, -17.6, 4.2)), (go_ - 0.2, (-16.8, -17.0, 4.2)), (go_ + 1.5, (-7.6, -9.0, 4.6)), (bl - 0.5, (-4.6, -10.4, 4.6)), (t1, (4.6, -14.6, 4.8))], [(t0, (-17, -9, 3.5)), (go_ - 0.2, (-17, -9, 3.5)), (go_ + 1.5, (-7.8, 6, 4.4)), (bl - 0.5, (-3.0, 6, 4.2)), (t1, (5.4, 6, 4.1))], 33)


# ================================================================== shot 14: simple shapes, and a stack of slices
def shot14(cam, film):
    t0, t1 = T.SHOT[14]; w = lambda x, n=0: word('k3', x, n); studio(); g = np.random.default_rng(3); s = ship(); K = 1.9; at = Vector((0, 0.5, 2.9)); s.location = at; s.scale = (K,) * 3; s.rotation_mode = 'QUATERNION'; q0 = Quaternion((0, 0, 1), -1.05) @ Quaternion((1, 0, 0), 0.12); s.rotation_quaternion = q0
    for o in s.children:
        if o.type == 'LIGHT': o.data.specular_factor = 0        # no blob on the shiny floor
    clay = pbr('raw', CLAY, 0.45, 0, 0.3); balls, tubes, cones = w('stretched') - 0.15, w('tubes') - 0.05, w('cones') - 0.05; first = w('simple') - 0.1
    raw = [('Sphere', prim('uv_sphere', clay, (-4.6, -1, 6.6), scale=(0.95,) * 3, segments=64, ring_count=32), balls), ('Cylinder', prim('cylinder', clay, (0, -1, 6.9), (0.5, 0.5, 0), radius=0.62, depth=1.7, vertices=64, bevel=0.03), tubes), ('Cone', prim('cone', clay, (4.6, -1, 6.6), (0.25, 0.2, 0), radius1=0.95, radius2=0, depth=1.8, vertices=64), cones)]
    where = {}
    for i, (k, o, cue) in enumerate(raw):
        where[k] = (o.location.copy(), cue); base = tuple(o.scale); on = first + 0.22 + 0.10 * i
        film.do(lambda t, f, o=o, b=base, on=on, cue=cue: put(o, f, scale=tuple(x * (0 if t < on else lerp(0.6, 1, sm(on, on + 0.22, t))) * (1 - sm(cue + 0.1, cue + 0.75, t)) for x in b)))
        label(film, {'Sphere': 'ball', 'Cylinder': 'tube', 'Cone': 'cone'}[k], o.location + Vector((0, 0, 1.45)), cue - 0.05, cue + 0.9, 0.7)
    where['Torus'] = where['Cylinder']; where['Cube'] = (where['Cone'][0], cones + 0.05); inv = q0.inverted(); parts = [o for o in s.children if o.type == 'MESH']
    for o in parts:
        src, cue = where[o.name.split('.')[0]]; end = o.location.copy(); beg = (inv @ (src - at)) / K; sc = tuple(o.scale); d = cue + g.uniform(0, 0.3); side = Vector(g.normal(size=3)) * 0.8
        def j(t, f, o=o, beg=beg, end=end, sc=sc, d=d, side=side, cue=cue): k = max(sm(d, d + 0.5, t), 1 - sm(first - 0.05 + 0.3 * (d - cue), first + 0.45 + 0.3 * (d - cue), t)); put(o, f, beg.lerp(end, k) + side * math.sin(math.pi * k), scale=tuple(x * min(1, 4 * k) for x in sc))
        film.do(j)
    film.do(lambda t, f: (setattr(s, 'location', at + UP * 0.10 * math.sin(t * 2.1)), s.keyframe_insert('location', frame=f)))
    print(len(parts), 'parts in the ship')
    # the mind, one slice at a time
    old = set(bpy.data.objects); mind(); mats = {o.name.split('.')[0]: o.data.materials[0] for o in set(bpy.data.objects) - old if o.type == 'MESH'}
    for o in set(bpy.data.objects) - old: bpy.data.objects.remove(o)
    film.key(sock(mats['core'], 'time'), lambda t: t * 0.3); hub = empty('stack', (17.5, 2, 3.0)); hub.scale = (0.037,) * 3; hub.rotation_euler = (0, 0, -HALF - 0.35); R = 100.0; step = 1.22 / 25; a, b = w('the', 1) + 0.1, w('slices') + 0.75; items = []
    for i in range(25):
        z = -0.5 + (i + 0.5) * step; pl, co = [], []
        for side in (-1, 1):
            o = lobe(z, side)
            if o is None: continue
            p, c = o; pl.append(slab(p * R, (z - step * 0.35) * R, (z + step * 0.35) * R, c * R, 0.012)); co.append(slab((c + (p - c) * 0.93) * R, (z - step * 0.72) * R, (z + step * 0.72) * R, c * R))
        if pl: items.append((z, pl, co))
    fine = step / 2.6
    for i in range(26):
        z = -0.71 + (i + 0.5) * fine; o = small_brain(z)
        if o is not None: p, c = o; items.append((z - 0.03, [slab(p * R, (z - fine * 0.32) * R, (z + fine * 0.32) * R, c * R, 0.01)], [slab((c + (p - c) * 0.94) * R, (z - fine * 0.7) * R, (z + fine * 0.7) * R, c * R)]))
    lo, hi = min(i[0] for i in items), max(i[0] for i in items)
    for z, pl, co in items:
        x = empty('slice', parent=hub); on = a + (b - a) * (z - lo) / (hi - lo)
        for kind, q in (('mind', pl), ('core', co)): v, t, uv = join(q); tri_mesh(kind, v, t, mats[kind], uv=uv).parent = x
        film.do(lambda t, f, x=x, on=on: put(x, f, UP * 150 * (1 - sm(on - 0.45, on, t)) ** 1.6, scale=0.0 if t < on - 0.45 else 1.0))
    fly(cam, film, [(t0, (0, -16.8, 5.2)), (w('cones') + 0.3, (0, -14.4, 4.8)), (w('cones') + 0.75, (0, -14.4, 4.8)), (a + 0.62, (15.5, -12.4, 4.2)), (t1, (17.0, -11.6, 5.0))], [(t0, (0, 0, 4.9)), (w('cones') + 0.3, (0, 0, 4.5)), (w('cones') + 0.75, (0, 0, 4.5)), (a + 0.62, (17.4, 2, 3.7)), (t1, (17.5, 2, 3.4))], 33)


# ================================================================== shot 15: where the camera stands
def shot15(cam, film):
    t0, t1 = T.SHOT[15]; w = lambda x, n=0: word('k4', x, n); D = 30.0; g = np.random.default_rng(11); studio(-11.5, -90); spot = w('spot')
    def inside(q, poly):
        x, y = poly[:, 0], poly[:, 1]; x2, y2 = np.roll(x, -1), np.roll(y, -1); c = (y > q[1]) != (y2 > q[1]); return bool((c & (q[0] < (x2 - x) * (q[1] - y) / np.where(c, y2 - y, 1) + x)).sum() % 2)
    o = outline(TEXAS, 12.6) + [2.4, 0.4]; P = []           # the very same dots as in shot 3
    while len(P) < 430:
        q = np.array([g.uniform(o[:, 0].min(), o[:, 0].max()), g.uniform(o[:, 1].min(), o[:, 1].max())])
        if inside(q, o) and all((q[0] - a[0]) ** 2 + (q[1] - a[1]) ** 2 > 0.30 for a in P[-400:]): P.append(q)
        elif g.random() < 0.0005: break
    closed = np.vstack([o, o[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))]; ln = np.linspace(0, L[-1], 230, endpoint=False); edge = np.c_[np.interp(ln, L, closed[:, 0]), np.interp(ln, L, closed[:, 1])]
    flat = np.vstack([P, edge]); n = len(flat); eye = np.array([0, -D, 0.0]); far = g.uniform(0.5, 1.62, n); pos = eye + (np.c_[flat[:, 0], np.zeros(n), flat[:, 1]] - eye) * far[:, None]
    m = glow('dots', GOLD, 2.2); scatter('dots', pos, 0.15 * far, m, sub=2); film.key(sock(m), lambda t: 2.0 + 3.5 * sm(spot - 0.1, spot + 0.1, t) - 2.6 * sm(spot + 0.15, spot + 0.9, t))
    # lines of sight, from the camera out to every seventh dot
    ray, nt = new_mat('sight'); see_through(ray, nt, (0.25, 0.6, 1.0), value(nt, 0.3, 'power')); parts = [tube([eye, (eye + p) / 2, p], 0.022, 5) for p in pos[::7]]; v, t, _ = join(parts); tri_mesh('sight', v, t, ray); show = w('all') - 0.2
    film.key(sock(ray), lambda t: 0.42 * sm(show, show + 0.5, t) * (1 - sm(spot - 0.9, spot - 0.3, t))); c = movie_camera(eye - np.array([0, 3.8, 0.2]), 2.2)
    film.do(lambda t, f: put(c, f, scale=2.2 * (1 - sm(spot - 0.75, spot - 0.4, t))))
    lamp('AREA', (22, -44, 16), 9000, (0.8, 0.9, 1.0), 8, look=(0, -33, 0), shine=0.3); label(film, 'the camera', Vector((0, -31.4, 7.6)), show - 0.1, spot - 1.2, 2.0, rot=(HALF, 0, HALF))
    line = np.vstack([edge, edge[:1]]); v, t, u = tube(np.c_[line[:, 0], np.zeros(len(line)), line[:, 1]], 0.05, 8); lm, nt = new_mat('line'); head = value(nt, 0, 'head'); out(nt, node(nt, 'ShaderNodeMixShader', {0: mth(nt, 'LESS_THAN', fac(nt, 'u'), head), 1: node(nt, 'ShaderNodeBsdfTransparent').outputs[0], 2: emission(nt, GOLD, 3.0)}).outputs[0])
    tri_mesh('outline', v, t, lm, dict(u=u)); film.key(sock(lm, 'head'), lambda t: 1.01 * sm(spot, spot + 0.55, t))
    # the viewfinder
    vf = sign('viewfinder', (0.75, 0.9, 1.0), 2.0); rig = empty('viewfinder', parent=cam); on = spot + 0.25; film.key(sock(vf), lambda t: sm(on, on + 0.15, t)); X, Y = 4.35, 2.35
    for sx in (-1, 1):
        for sy in (-1, 1): prim('cube', vf, (sx * (X - 0.35), sy * Y, -10), scale=(0.38, 0.03, 0.01), size=2, parent=rig); prim('cube', vf, (sx * X, sy * (Y - 0.35), -10), scale=(0.03, 0.38, 0.01), size=2, parent=rig)
    for sc in ((0.28, 0.02, 0.01), (0.02, 0.28, 0.01)): prim('cube', vf, (0, 0, -10), scale=sc, size=2, parent=rig)
    film.do(lambda t, f: put(rig, f, scale=0.0 if t < on else lerp(1.15, 1, sm(on, on + 0.35, t))))
    tag = lambda s, a, b: label(film, s, (0, -2.5, -10), a, b, 0.42, rot=(0, 0, 0), parent=cam); tag('from the side', t0 + 0.5, spot - 1.2); tag('from the one right spot', on, 1e9)
    beg = w('they'); end = spot + 0.05
    def go(t, f):
        k = sm(beg - 0.2, end, t); an = lerp(1.42 - 0.10 * sm(t0, beg, t), 0, k); r = lerp(62, D, k); z = lerp(17, 0, k); put(cam, f, Vector((math.sin(an) * r, lerp(-5, 0, k) - math.cos(an) * r, z)), vl((0, -8.8, -1.0), (0, 0, 0), k))
    film.do(go)
    def push(t, f): cam.data.lens = 35 + 2.2 * max(0, t - on) / (t1 - on); cam.data.keyframe_insert('lens', frame=f)       # a slow push in, from the same spot, so the dots stay lined up
    film.do(push)


# ================================================================== shot 16: words first
def shot16(cam, film):
    import wave
    t0, t1 = T.SHOT[16]; studio(); a = T.LINE['k5']; X = 4.7; W = T.W['k5']['words']; cue = word('k5', 'cue'); play = lambda t: X * (t - a)
    with wave.open(os.path.join(T.ROOT, 'audio', 'k5.wav')) as f: x = np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768; sr = f.getframerate()
    n = int(len(x) / sr * 26); h = np.array([np.abs(x[int(i * len(x) / n):int((i + 1) * len(x) / n)]).max() for i in range(n)]); h = 0.06 + 1.5 * h / h.max(); px = (np.arange(n) + 0.5) * X / 26
    bv = np.array([(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], float); bt = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
    V = (bv[None] * np.stack([np.full(n, 0.055), np.full(n, 0.055), h], 1)[:, None] + np.stack([px, np.zeros(n), np.full(n, 1.75)], 1)[:, None]).reshape(-1, 3); m, nt = new_mat('wave'); hd = value(nt, 0, 'head'); d = mth(nt, 'SUBTRACT', hd, fac(nt, 'x')); done = mth(nt, 'GREATER_THAN', d, 0.0)
    hot = mth(nt, 'MULTIPLY', done, mth(nt, 'POWER', 2.718, mth(nt, 'MULTIPLY', d, -1.6))); out(nt, emission(nt, mix(nt, done, (0.10, 0.22, 0.45), (0.25, 0.62, 1.0)), mth(nt, 'ADD', mth(nt, 'ADD', 0.25, mth(nt, 'MULTIPLY', done, 0.6)), mth(nt, 'MULTIPLY', hot, 3.0))))
    tri_mesh('wave', V, (bt[None] + (np.arange(n) * 8)[:, None, None]).reshape(-1, 3), m, dict(x=np.repeat(px, 8))); film.key(sock(m, 'head'), play)
    ph = glow('playhead', (1, 0.95, 0.85), 5); o = prim('cube', ph, (0, 0, 1.75), scale=(0.025, 0.03, 1.75), size=2); film.do(lambda t, f: put(o, f, Vector((min(max(play(t), -0.6), px[-1] + 0.4), -0.02, 1.75))))
    metal = pbr('post', (0.10, 0.12, 0.16), 0.3, 0.8); text_ = "The words came first. I measured when each one is spoken, so every light comes on right on cue.".split(); hues = (AMBER, ICE, GOLD, VIOLET)
    for i, (s, (_, u, e)) in enumerate(zip(text_, W)):
        z = 4.3 + 1.25 * (i % 3); x0 = X * u; on = a + u; c = hues[i % 4]; lm = lit('bulb', c, 0.10, 0.25, 1.9); lt = sign('said', tuple(0.45 * q + 0.55 for q in c), 2.4)
        prim('cylinder', metal, (x0, 0.45, z / 2), radius=0.03, depth=z, vertices=12); prim('uv_sphere', lm, (x0, 0.45, z), scale=(0.24,) * 3, segments=32, ring_count=16); text(s.strip('.,'), 0.74, lt, (x0 + 0.42, 0.45, z + 0.02), align='LEFT', extrude=0.03)
        tm = sign('time', (0.6, 0.75, 1.0), 1.4); text('%.2f s' % u, 0.27, tm, (x0, -0.3, 0.42 if i % 2 else 0.12), extrude=0); lv = lambda t, on=on: sm(on - 0.03, on + 0.08, t) * (1 + 0.9 * sm(cue - 0.03, cue + 0.08, t) - 0.7 * sm(cue + 0.2, cue + 1.0, t))
        film.key(sock(lm), lv); film.key(sock(lt), lambda t, lv=lv: 0.045 + 0.95 * min(1.3, lv(t))); film.key(sock(tm), lambda t, on=on: 0.12 + 0.88 * sm(on - 0.03, on + 0.08, t))
    lamp('AREA', (16, -10, 14), 1500, (0.7, 0.85, 1.0), 12, look=(16, 0, 2), shine=0.3); r = word('k5', 'right'); x1 = play(r) - 2.0; mid = px[-1] / 2 + 0.6
    fly(cam, film, [(t0, (1.2, -13.6, 4.2)), (a + 0.9, (3.0, -13.6, 4.2)), (r - 1.6, (x1 - 6.0, -13.8, 4.3)), (r - 0.5, (x1 - 5.0, -15.5, 4.8)), (cue + 0.2, (mid, -31.4, 7.0)), (t1, (mid, -32.4, 7.2))], [(t0, (2.2, 0, 3.8)), (a + 0.9, (4.0, 0, 3.8)), (r - 1.6, (x1 - 4.8, 0, 3.8)), (r - 0.5, (x1 - 4.2, 0, 3.8)), (cue + 0.2, (mid, 0, 3.4)), (t1, (mid, 0, 3.4))], 33)


# ================================================================== shot 17: mistakes
def shot17(cam, film):
    t0, t1 = T.SHOT[17]; w = lambda x, n=0: word('k6', x, n); studio(); size = (11.2, 6.3); scan, let, look, fix, again = w('scan'), w('letters'), w('so'), w('fixed'), w('tried'); Z = 4.7
    for x, bad, good, cue, flip in ((-6.6, 'first-0400.png', 'f0400.png', scan, fix - 0.1), (6.6, 'first-0720.png', 'f0720.png', let, again - 0.1)):
        c = Vector((x, 0, Z)); hub = empty('card', c); a, _ = picture('bad', os.path.join(MADE, bad), size, (0, -0.09, 0)); b, _ = picture('good', os.path.join(FRAMES, good), size, (0, 0.09, 0), back=True); a.parent = b.parent = hub
        prim('cube', pbr('card', (0.04, 0.05, 0.07), 0.3, 0.6), (0, 0, 0), scale=(size[0] / 2, 0.06, size[1] / 2), size=2, parent=hub); e = lit('edge', (1, 1, 1), 0.1); m, nt = new_mat('edge'); k = value(nt, 0, 'power'); out(nt, emission(nt, mix(nt, k, (1.0, 0.12, 0.07), (0.10, 1.0, 0.35)), 3.0)); frame_of(size, (0, 0, 0), m, hub, 0.08)
        film.key(sock(m), lambda t, flip=flip: sm(flip + 0.3, flip + 0.5, t))
        def j(t, f, hub=hub, flip=flip, c=c, x=x): k = sm(flip, flip + 0.75, t); hub.rotation_euler = (0, 0, math.pi * k * (1 if x < 0 else -1)); hub.keyframe_insert('rotation_euler', frame=f); put(hub, f, c + Vector((0, -2.2 * math.sin(math.pi * k), 0.06 * math.sin(t * 1.5 + x))))
        film.do(j); label(film, 'FIRST TRY', c + Vector((0, 0, 4.0)), t0 + 0.35, flip + 0.2, 0.95, (1.0, 0.45, 0.36)); label(film, 'FIXED', c + Vector((0, 0, 4.0)), flip + 0.6, 1e9, 0.95, (0.45, 1.0, 0.6))
    fly(cam, film, [(t0, (0, -26, 6.0)), (scan - 0.7, (-2.0, -22.5, 5.4)), (scan + 0.3, (-6.2, -14.6, 5.0)), (let - 0.5, (-6.0, -13.8, 5.0)), (let + 0.35, (6.2, -14.4, 5.0)), (look, (6.4, -13.8, 5.0)), (fix - 0.15, (0.4, -25.2, 5.8)), (t1, (0, -24.4, 5.7))], [(t0, (0, 0, 4.8)), (scan - 0.7, (-1.5, 0, 4.8)), (scan + 0.3, (-6.5, 0, 5.15)), (let - 0.5, (-6.5, 0, 5.15)), (let + 0.35, (6.5, 0, 5.15)), (look, (6.5, 0, 5.15)), (fix - 0.15, (0, 0, 5.0)), (t1, (0, 0, 5.0))], 35)


# ================================================================== shot 18: every idea has a note
HARP = [('DALLAS', 'D', 4, CORAL), ('TEXAS', 'F#', 5, GOLD), ('CAPITAL', 'A', 6, ICE), ('AUSTIN', 'D', 8, VIOLET)]
def harp_times(): return [word('k7', 'every') + i * 0.42 for i in range(4)], word('k7', 'chord')
def shot18(cam, film):
    """Four strings. In a real major chord the notes shake at 4 : 5 : 6 : 8, so that is how many waves each one gets."""
    t0, t1 = T.SHOT[18]; studio(); each, chord = harp_times(); metal = pbr('post', (0.10, 0.12, 0.16), 0.3, 0.85, 0.4); x0, x1 = -4.6, 9.0
    for x in (x0, x1): prim('cylinder', metal, (x, 0, 4.3), radius=0.13, depth=8.6, vertices=32); prim('uv_sphere', metal, (x, 0, 8.65), scale=(0.24,) * 3)
    for i, ((nm, note, k, c), cue) in enumerate(zip(HARP, each)):
        z = 1.7 + i * 2.0; m = lit('string', c, 0.25, 0.3, 2.6); u = np.linspace(0, 1, 60 * k); v, t, _ = tube(np.c_[x0 + (x1 - x0) * u, np.zeros(len(u)), np.sin(math.pi * k * u)], 0.055, 10); o = tri_mesh(nm, v, t, m, smooth=True); o.location = (0, 0, z)
        ring = lambda t, cue=cue: max(math.exp(-1.15 * (t - cue)) if t >= cue else 0, 1.25 * math.exp(-0.42 * (t - chord)) if t >= chord else 0)
        film.do(lambda t, f, o=o, k=k, cue=cue, ring=ring: put(o, f, scale=(1, 1, max(0.0008, abs(0.62 * ring(t))) * math.cos(2 * math.pi * 0.45 * k * (t - cue)) if ring(t) > 0.01 else 0.0008)))
        film.key(sock(m), lambda t, r=ring: min(1.2, (0.12 + 1.1 * r(t)) * sm(each[0] - 0.5, each[0], t))); s = sign('name', tuple(0.55 * q + 0.45 for q in c), 2.4); text(nm, 0.95, s, (x0 - 0.7, 0, z), align='RIGHT', extrude=0.03, spacing=1.05); text(note, 1.15, s, (x1 + 0.6, 0, z), align='LEFT', extrude=0.03); film.key(sock(s), lambda t, r=ring: (0.10 + 0.95 * min(1, 1.6 * r(t))) * sm(each[0] - 0.5, each[0], t))
        for x in (x0, x1): prim('torus', m, (x, 0, z), (0, HALF, 0), major_radius=0.17, minor_radius=0.05)
    for o in [o for o in bpy.data.objects if o.type in ('MESH', 'FONT') and o.name.split('.')[0] in ('Cylinder', 'Sphere', 'Torus') or o.type == 'FONT']:
        b = tuple(o.scale); film.do(lambda t, f, o=o, b=b: put(o, f, scale=b if t > each[0] - 0.55 else 0.0))
    # the lines of code that play it
    im = bpy.data.images.load(os.path.join(MADE, 'notes.png')); m, nt = new_mat('notes'); tx = node(nt, 'ShaderNodeTexImage', {0: node(nt, 'ShaderNodeUVMap').outputs[0]}); tx.image = im; see_through(m, nt, tx.outputs[0], value(nt, 1, 'power')); w_ = 24; h_ = w_ * im.size[1] / im.size[0]; c = Vector((1.0, 9, 6.2))
    tri_mesh('notes', [(c.x - w_ / 2, c.y, c.z - h_ / 2), (c.x + w_ / 2, c.y, c.z - h_ / 2), (c.x + w_ / 2, c.y, c.z + h_ / 2), (c.x - w_ / 2, c.y, c.z + h_ / 2)], [(0, 1, 2), (0, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); film.key(sock(m), lambda t: 2.4 * sm(t0 + 0.2, t0 + 0.9, t) * (1 - sm(each[0] - 0.65, each[0] - 0.2, t)))
    fly(cam, film, [(t0, (1.5, -10.5, 6.4)), (each[0], (0.6, -20.6, 5.4)), (chord, (0.8, -21.0, 5.2)), (t1, (1.4, -22.4, 5.4))], [(t0, (1.2, 6, 6.2)), (each[0], (0.6, 0, 4.7)), (chord, (0.8, 0, 4.7)), (t1, (0.9, 0, 4.6))], 33)


# ================================================================== shot 19: every picture in the film
def shot19(cam, film):
    COLS = T.COLS; t0, t1 = T.SHOT[19]; w = lambda x, n=0: word('k8', x, n); n = T.frames(19)[0]; world(True, (0.0012, 0.003, 0.008)); stars(); R = 100.0; layers = 30; step = 1.22 / layers; spots = []; g = np.random.default_rng(2)
    # walk round every layer of the mind, from the top down, leaving a picture at every stride
    rings = []
    for i in range(layers):
        z = 0.72 - (i + 0.5) * step
        for side in (-1, 1):
            o = lobe(z, side)
            if o is None: continue
            p, c = o; q = np.roll(p[::-side] * R, 310, 0); q = np.vstack([q, q[:1]]); seg = np.linalg.norm(np.diff(q, axis=0), axis=1); rings.append((z * R, side, q, np.r_[0, np.cumsum(seg)], c * R))
    total = sum(r[3][-1] for r in rings); wide = total / n; left, k = 0.0, 0; P, A = [], []
    for z, side, q, L, c in rings:
        m = round(L[-1] / wide)
        for u in (np.arange(m) + 0.5) / m * L[-1]:
            a, b = [np.array([np.interp((u + e) % L[-1], L, q[:, j]) for j in (0, 1)]) for e in (-wide * 0.45, wide * 0.45)]; mid = (a + b) / 2; d = b - a; nrm = np.array([d[1], -d[0]]); nrm = nrm * (1 if nrm @ (mid - c) > 0 else -1); P.append((*(mid + nrm / np.linalg.norm(nrm) * 0.4), z)); A.append(nrm / np.linalg.norm(nrm))
    P, A = np.array(P)[:n], np.array(A)[:n]; N = len(P); pw = wide * 0.93; ph = pw * 9 / 16; rows = -(-n // COLS); print(N, 'pictures of', n, 'width %.2f, layer %.2f' % (wide, step * R))
    X = np.c_[-A[:, 1], A[:, 0], np.zeros(N)]; Zup = np.array([0, 0, 1.0]); V = np.stack([P - X * pw / 2 - Zup * ph / 2, P + X * pw / 2 - Zup * ph / 2, P + X * pw / 2 + Zup * ph / 2, P - X * pw / 2 + Zup * ph / 2], 1).reshape(-1, 3)
    i = np.arange(N); cu, cv = i % COLS / COLS, 1 - (i // COLS + 1) / rows; eps = 0.0002; UV = np.stack([np.c_[cu + eps, cv + eps], np.c_[cu + 1 / COLS - eps, cv + eps], np.c_[cu + 1 / COLS - eps, cv + 1 / rows - eps], np.c_[cu + eps, cv + 1 / rows - eps]], 1).reshape(-1, 2); F = np.concatenate([np.c_[i * 4, i * 4 + 1, i * 4 + 2], np.c_[i * 4, i * 4 + 2, i * 4 + 3]])
    im = bpy.data.images.load(os.path.join(MADE, 'wall.jpg')); im.colorspace_settings.name = 'AgX Base sRGB'; m, nt = new_mat('pictures'); tx = node(nt, 'ShaderNodeTexImage', {0: node(nt, 'ShaderNodeUVMap').outputs[0]}); tx.image = im
    hd = value(nt, 0, 'head'); pwv = value(nt, 1, 'power'); front = node(nt, 'ShaderNodeNewGeometry').outputs['Backfacing']; d = mth(nt, 'SUBTRACT', hd, fac(nt, 'idx')); lit_ = mth(nt, 'MULTIPLY', mth(nt, 'GREATER_THAN', d, 0.0), mth(nt, 'POWER', 2.718, mth(nt, 'MULTIPLY', mth(nt, 'MAXIMUM', d, 0.0), -0.055)))
    e = mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', 1.0, mth(nt, 'MULTIPLY', front, 0.9)), mth(nt, 'ADD', pwv, mth(nt, 'MULTIPLY', lit_, value(nt, 0, 'gain')))); c = mix(nt, mth(nt, 'MULTIPLY', lit_, 0.04, clamp=True), tx.outputs[0], (1.0, 0.75, 0.4)); out(nt, emission(nt, c, e)); tri_mesh('pictures', V, F, m, dict(idx=np.repeat(i, 4)), uv=UV)
    glow_ = [slab((c + (q[:-1] - c) * 0.955), z - step * R * 0.12, z + step * R * 0.12, c) for z, side, q, L, c in rings]; v, t, uv = join(glow_); gm = glow('core', AMBER, 0.5); tri_mesh('core', v, t, gm); film.key(sock(gm), lambda t: 0.10 + 0.02 * math.sin(t * 1.4))
    # start close to one row, where the light will run past at the film's own speed: 24 pictures a second
    side_ = (A[:, 0] < -0.93) & (abs(P[:, 1] + 8) < 30) & (P[:, 0] < -20) & (abs(P[:, 2] - 14) < step * R * 0.6); mid = int(np.median(np.where(side_)[0])); at = Vector(P[mid]); nr = Vector((*A[mid], 0)); run = w('shown') + 0.05
    film.key(sock(m, 'head'), lambda t: mid - 6 + 24 * (t - run) if t > run - 0.2 else -100.0); film.key(sock(m, 'gain'), lambda t: 3.4 * sm(run - 0.2, run, t) * (1 - sm(w('second') + 1.1, w('second') + 2.0, t))); film.key(sock(m), lambda t: 1.15 - 0.75 * sm(run - 0.4, run, t) * (1 - sm(w('second') + 1.1, w('second') + 2.0, t)))
    lk = [(t0, at + Vector((0, 6, 1))), (w('more'), at + Vector((0, 2, 0))), (w('second') + 0.1, at + Vector((4, 0, 0))), (w('looked') + 0.8, (0, 0, 2)), (t1, (0, 0, -3))]; cp = [(t0, at + nr * 15 + Vector((0, 9, 2.0))), (w('more'), at + nr * 34 + Vector((0, 4, 3))), (w('second') + 0.1, at + nr * 58 + Vector((0, 0, 5))), (w('looked') + 0.8, (-300, -70, 34)), (t1, (-345, -88, 40))]
    a, b = sign('title', (1.0, 0.92, 0.8), 2.4), sign('credit', (0.70, 0.84, 1.0), 1.25); z1, z2 = w('film') - 0.05, w('too') + 0.75; flat = (0, 0, 0)
    o1 = text('INSIDE THE MIND', 0.72, a, (0, -1.86, -10), flat, spacing=1.14, parent=cam); o2 = text('Written, built and scored in code by Claude (Anthropic)   |   Pictures: Blender   |   Voices: AI-generated, OpenAI', 0.165, b, (0, -2.52, -10), flat, extrude=0, spacing=1.05, parent=cam)
    film.key(sock(a), lambda t: sm(z1, z1 + 0.4, t)); film.key(sock(b), lambda t: sm(z2, z2 + 0.4, t)); film.do(lambda t, f: [put(o, f, scale=0.0 if t < z - 0.02 else lerp(0.93, 1, sm(z, z + 0.5, t))) for o, z in ((o1, z1), (o2, z2))])
    s = ship(); sp = [(w('second'), (-7.5, 0.8, -14)), (w('looked') + 0.6, (-2.6, 1.2, -16)), (t1 - 1.2, (2.2, 1.5, -40)), (t1, (3.2, 1.6, -70))]
    def go(t, f):
        c, l = path(cp, t), path(lk, t); Q = (Vector(l) - Vector(c)).to_track_quat('-Z', 'Y'); put(cam, f, c, quat=Q); p, q = path(sp, t), path(sp, t + 0.1); d = q - p + Vector((0, 0, -0.35)); put(s, f, Vector(c) + Q @ p, quat=(Q @ d).to_track_quat('Y', 'Z'), roll=-0.2, scale=1.0 if t > w('second') + 0.02 else 0.0)
    film.do(go); cam.data.lens = 35
