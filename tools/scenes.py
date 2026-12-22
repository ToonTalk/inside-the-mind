"""Inside the Mind: the shapes, places and first six shots (the one-minute film)."""
import math
import bpy
import numpy as np
from mathutils import Vector, Quaternion, Matrix
from kit import *
import timing as T
word = T.word
UP = Vector((0, 0, 1)); HALF = math.pi / 2


# ================================================================== big shapes
def tube(pts, r, sides=10):
    """A round tube through points: vertices, triangles, and u = 0..1 along it."""
    P = np.array(pts, float); n = len(P); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    ref = np.array([0, 0, 1.0]) if abs(d[:, 2]).mean() < 0.8 else np.array([1.0, 0, 0])
    a = np.cross(d, ref); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, d)
    th = np.arange(sides) / sides * 2 * math.pi
    v = (P[:, None] + r * (np.cos(th)[None, :, None] * a[:, None] + np.sin(th)[None, :, None] * b[:, None])).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(sides), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (j + 1) % sides
    q = np.stack([i * sides + j, i * sides + k, (i + 1) * sides + k, (i + 1) * sides + j], 1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return v, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), np.repeat(s / s[-1], sides)

def join(parts):
    """Join [(v, t, *per-vertex arrays)] into one set."""
    V, F, X, n = [], [], [[] for _ in parts[0][2:]], 0
    for p in parts:
        V.append(p[0]); F.append(p[1] + n); n += len(p[0])
        for x, a in zip(X, p[2:]): x.append(a)
    return (np.concatenate(V), np.concatenate(F), *[np.concatenate(x) for x in X])

def slab(ring, z0, z1, center, bevel=0.0):
    """A flat slice with the given outline (N x 2). Returns v, tris, uv (v is 0 on the flat faces)."""
    n = len(ring); c = np.asarray(center, float); per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]
    inn = c + (ring - c) * (1 - bevel)
    def lay(r, z, uv_v): return np.c_[r, np.full(n, z)], np.c_[per, np.full(n, uv_v)]
    L = [lay(inn, z1, 0), lay(ring, z1 - (z1 - z0) * 0.12, 0), lay(ring, z1 - (z1 - z0) * 0.12, 1), lay(ring, z0 + (z1 - z0) * 0.12, 0.002), lay(ring, z0 + (z1 - z0) * 0.12, 0), lay(inn, z0, 0)]
    v = np.concatenate([l[0] for l in L] + [[[*c, z1], [*c, z0]]]); uv = np.concatenate([l[1] for l in L] + [[[0, 0], [0, 0]]])
    i = np.arange(n); k = (i + 1) % n; t = []
    for a, b in ((0, 1), (2, 3), (4, 5)):
        t += [np.c_[a * n + i, b * n + i, b * n + k], np.c_[a * n + i, b * n + k, a * n + k]]
    t += [np.c_[np.full(n, 6 * n), i, k], np.c_[np.full(n, 6 * n + 1), 5 * n + k, 5 * n + i]]
    return v, np.concatenate(t), uv

def lobe(z, side, N=620):
    """The outline of one half of the mind at height z (-1..1), or None above and below it."""
    top, bot = 0.72, 0.5
    k = 1 - abs(z / top) ** 2.2 if z > 0 else 1 - abs(z / bot) ** 3.0
    if k <= 0.02: return None
    k = k ** (1 / 2.3); th = np.arange(N) / N * 2 * math.pi; a = 0.52 * k; b = 1.0 * k
    c = np.array([0.33 * side * k ** 0.5, 0.04 * z]); d = np.c_[np.cos(th), np.sin(th)]; n = 2.3
    b = np.where(d[:, 1] > 0, b * 0.96, b); r = ((abs(d[:, 0]) / a) ** n + (abs(d[:, 1]) / b) ** n) ** (-1 / n)
    p = c + d * r[:, None]; q = np.c_[p, np.full(N, z)]; w = q + 0.10 * np.c_[perlin(q * 3 + 7), perlin(q * 3 + 31), perlin(q * 3 + 53)]
    g = perlin(w * [5.2, 4.2, 5.2]); fold = -0.085 * np.exp(-(g / 0.10) ** 2) + 0.03 * np.minimum(abs(g) * 3, 1)
    p = c + d * (r * (1 + fold * 1.25))[:, None]
    gap = 0.014 + 0.05 * max(0, z); p[:, 0] = side * np.maximum(side * p[:, 0], gap); return p, c

def small_brain(z, N=360):
    k = 1 - ((z + 0.47) / 0.24) ** 2
    if k <= 0.03: return None
    k = k ** 0.5; th = np.arange(N) / N * 2 * math.pi; c = np.array([0, -0.66]); d = np.c_[np.cos(th), np.sin(th)]
    return c + d * [0.52 * k, 0.36 * k] * (1 + 0.012 * np.sign(np.sin(th * 34)))[:, None], c

def mind(R=100.0, layers=25, fog=None):
    """The artificial mind: a moon-sized brain built of layers, glowing in the gaps."""
    plates, core, step = [], [], 1.22 / layers
    for i in range(layers):
        z = -0.5 + (i + 0.5) * step
        for side in (-1, 1):
            o = lobe(z, side)
            if o is None: continue
            p, c = o; plates.append(slab(p * R, (z - step * 0.35) * R, (z + step * 0.35) * R, c * R, 0.012))
            core.append(slab((c + (p - c) * 0.93) * R, (z - step * 0.72) * R, (z + step * 0.72) * R, c * R))
    fine = step / 2.6
    for i in range(26):
        z = -0.71 + (i + 0.5) * fine
        o = small_brain(z)
        if o is None: continue
        p, c = o; plates.append(slab(p * R, (z - fine * 0.32) * R, (z + fine * 0.32) * R, c * R, 0.01))
        core.append(slab((c + (p - c) * 0.94) * R, (z - fine * 0.7) * R, (z + fine * 0.7) * R, c * R))
    v, t, uv = join(plates); edge = windows('mind edge', (0.85, 4.0), fill=0.42, power=5.0, body=(0.05, 0.055, 0.07))
    shell = tri_mesh('mind', v, t, edge, uv=uv)
    m, nt = new_mat('mind core'); co = node(nt, 'ShaderNodeTexCoord').outputs['Object']; tm = value(nt, 0, 'time')
    n = node(nt, 'ShaderNodeTexNoise', {'Vector': co, 'W': tm, 'Scale': 0.035, 'Detail': 4, 'Roughness': 0.6}, noise_dimensions='4D').outputs[0]
    k = ramp(nt, n, 0.40, 0.70); c = mix(nt, k, (0.55, 0.05, 0.012), (1.0, 0.42, 0.11)); pw = value(nt, 1.0, 'power')
    out(nt, emission(nt, c, mth(nt, 'MULTIPLY', pw, mth(nt, 'ADD', 0.10, mth(nt, 'MULTIPLY', mth(nt, 'POWER', k, 2.2), 3.4)))))
    v, t, uv = join(core); tri_mesh('core', v, t, m); return m

def surface_point(az, z, R=100.0, out_=1.05):
    """A point on the mind's outside, seen from the -X side."""
    p, c = lobe(z, -1); a = np.array([math.cos(az), math.sin(az)]); d = p - c; i = np.argmax((d @ a) / np.linalg.norm(d, axis=1))
    return Vector((*((c + d[i] * out_) * R), z * R))


# ================================================================== shot 1: arrival
def shot1(cam, film):
    world(); stars(); core = mind(); s = ship()
    lamp('SUN', (0, 0, 0), 2.6, (0.75, 0.87, 1.0), look=(0.55, 0.5, -0.62)); lamp('SUN', (0, 0, 0), 1.1, (1.0, 0.5, 0.25), look=(-0.7, -0.35, 0.3), shadow=False)
    gate = Vector((-52, -14, 1.2))
    film.key(sock(core, 'time'), lambda t: t * 0.12)
    cp = [(0, (-392, -118, 44)), (4.5, (-318, -92, 32)), (9.6, (-196, -48, 12))]
    sp = [(0, (-3.6, -2.6, -3.0)), (0.5, (-3.3, -2.0, -4.2)), (2.4, (-2.0, -1.15, -8.0)), (5.0, (-1.6, -1.2, -17)), (7.4, (-0.6, -1.6, -42)), (9.6, (0.4, -1.4, -108))]
    def at(t):
        c = path(cp, t); return c + (Vector((-10, 0, 6)) - c).to_track_quat('-Z', 'Y') @ path(sp, t)
    def go(t, f):
        c = path(cp, t); p = at(t); q = at(t + 0.05); look = Vector((-10, 0, 6))
        put(cam, f, c, look, roll=0.03 * (1 - sm(0, 8, t)))
        d = (q - p).normalized() if (q - p).length > 1e-4 else Vector((1, 0.2, 0))
        put(s, f, p + Vector((0, 0, 0.05 * math.sin(t * 2.3))), quat=d.to_track_quat('Y', 'Z'), roll=0.35 * (sm(1.6, 3, t) - sm(3, 5.5, t)))
    film.do(go); cam.data.lens = 34


def focus(cam, film, fstop, at):
    d = cam.data.dof; d.use_dof = True; d.aperture_fstop = fstop
    def j(t, f): d.focus_distance = max(0.5, (at(t) - cam.location).length); d.keyframe_insert('focus_distance', frame=f)
    film.do(j)


# ================================================================== the inside
def panels(name, z, up, size=(160, 300), fog=(10, 90), fill=0.05, power=2.0, y0=-40, body=(0.02, 0.026, 0.036), rough=0.35, lines=0.06):
    """A floor or ceiling of dark plates, with a few lit cells and thin glowing seams."""
    m, nt = new_mat(name); g = node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeTexCoord').outputs['Object']})
    x, y = mth(nt, 'DIVIDE', g.outputs[0], 2.0), mth(nt, 'DIVIDE', g.outputs[1], 2.0)
    fx, fy = mth(nt, 'FRACT', x), mth(nt, 'FRACT', y)
    rn = node(nt, 'ShaderNodeTexWhiteNoise', {0: node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'FLOOR', x), 1: mth(nt, 'FLOOR', y)}).outputs[0]}, noise_dimensions='3D')
    ex = mth(nt, 'MINIMUM', fx, mth(nt, 'SUBTRACT', 1.0, fx)); ey = mth(nt, 'MINIMUM', fy, mth(nt, 'SUBTRACT', 1.0, fy)); e = mth(nt, 'MINIMUM', ex, ey)
    seam = mth(nt, 'LESS_THAN', e, 0.012); inner = mth(nt, 'MULTIPLY', mth(nt, 'GREATER_THAN', e, 0.36), mth(nt, 'LESS_THAN', rn.outputs[0], fill))
    hue = node(nt, 'ShaderNodeSeparateColor', {0: rn.outputs[1]}).outputs[0]
    c = mix(nt, mth(nt, 'GREATER_THAN', hue, 0.6), AMBER, ICE)
    p = mth(nt, 'MULTIPLY', mth(nt, 'ADD', mth(nt, 'MULTIPLY', seam, lines), mth(nt, 'MULTIPLY', inner, power)), fogk(nt, *fog))
    rg = mth(nt, 'ADD', rough, mth(nt, 'MULTIPLY', rn.outputs[0], 0.18))
    out(nt, node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': body, 'Metallic': 0.7, 'Roughness': rg, 'Emission Color': c, 'Emission Strength': p}).outputs[0])
    a, b = size; v = [(-a / 2, y0, z), (a / 2, y0, z), (a / 2, y0 + b, z), (-a / 2, y0 + b, z)]
    return tri_mesh(name, v, [(0, 1, 2), (0, 2, 3)] if up else [(0, 2, 1), (0, 3, 2)], m)

def numbers(n, place, size=(0.35, 1.0), fog=(18, 85), seed=3, power=1.0, kinds=44):
    """A swarm of the mind's own numbers. place(rng, n) gives the positions."""
    g = np.random.default_rng(seed); m, nt = new_mat('numbers'); tm = value(nt, 0, 'time'); pw = value(nt, power, 'power')
    c = mix(nt, mth(nt, 'GREATER_THAN', fac(nt, 'hue'), 0.90), (0.20, 0.45, 0.85), AMBER)
    tw = mth(nt, 'SINE', mth(nt, 'ADD', mth(nt, 'MULTIPLY', tm, mth(nt, 'ADD', 1.0, mth(nt, 'MULTIPLY', fac(nt, 'rnd'), 4.0))), mth(nt, 'MULTIPLY', fac(nt, 'rnd'), 50.0)))
    b = mth(nt, 'MULTIPLY', mth(nt, 'ADD', 0.55, mth(nt, 'MULTIPLY', tw, 0.4)), mth(nt, 'ADD', 0.25, mth(nt, 'MULTIPLY', mth(nt, 'POWER', fac(nt, 'hue'), 3.0), 2.4)))
    out(nt, emission(nt, c, mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', b, fogk(nt, *fog)), pw)))
    P = place(g, n); n = len(P); k = g.integers(0, kinds, n)
    for i in range(kinds):
        x = g.normal() * (0.05 if i % 2 else 0.8); w = np.where(k == i)[0]
        if len(w): scatter('num', P[w], g.uniform(*size, len(w)), m, dict(rnd=g.random(len(w)), hue=g.random(len(w))), base=text_tris(('%.4f' if i % 2 else '%.2f') % x))
    return m

def shot2(cam, film):
    world(False, (0.001, 0.0025, 0.006)); s = ship()
    panels('floor', -7, True, fill=0.10, power=2.2); panels('ceiling', 7, False, fill=0.10, power=2.2)
    def place(g, n):
        p = np.c_[g.uniform(-30, 30, n), g.uniform(-5, 175, n), g.uniform(-6.2, 6.2, n)]
        r = np.hypot(p[:, 0], p[:, 2] * 1.15); hero = (abs(p[:, 0]) < 7.5) & (p[:, 1] > 48) & (p[:, 1] < 74) & (p[:, 2] > -3.5)
        return p[(r > 3.1) & ~hero]
    num = numbers(3000, place); film.key(sock(num, 'time'), lambda t: t); film.key(sock(num), lambda t: 1 - 0.72 * sm(word('s2', 'one') + 0.4, word('s2', 'one') + 1.3, t))
    metal = pbr('rib', (0.05, 0.06, 0.08), 0.35, 0.9); strip = glow('strip', AMBER, 5, (20, 95)); cool = glow('strip2', ICE, 3.2, (20, 95))
    for i in range(12):
        y = i * 14 + 4
        for sx in (-1, 1):
            prim('cube', metal, (15 * sx, y, 0), scale=(0.7, 0.7, 7), size=2, bevel=0.12); prim('cube', strip if i % 3 else cool, (14.25 * sx, y, 0), scale=(0.04, 0.12, 6.6), size=2)
        prim('cube', metal, (0, y, 6.8), scale=(15, 0.45, 0.35), size=2, bevel=0.1); prim('cube', metal, (0, y, -6.8), scale=(15, 0.45, 0.35), size=2, bevel=0.1)
        prim('cube', strip if i % 3 else cool, (0, y - 0.47, 6.6), scale=(13.5, 0.03, 0.05), size=2); prim('cube', strip if i % 3 else cool, (0, y - 0.47, -6.6), scale=(13.5, 0.03, 0.05), size=2)
    slow = word('s2', 'one')
    def y(t):
        a = t - T.SHOT[2][0]; b = slow - T.SHOT[2][0]
        if a < b: return 18 * a
        k = min(a - b, 1.6); return 18 * b + 18 * k - 17.2 * k * k / 3.2 + 0.8 * max(0, a - b - 1.6)
    end = y(T.SHOT[2][1]); hero = sign('hero', (0.62, 0.8, 1.0), 2.2); qm = sign('question', AMBER, 5)
    text('0.0417', 2.7, hero, (-0.6, end + 5.2, 1.0), extrude=0.09); q = text('?', 2.7, qm, (4.75, end + 5.2, 1.0), extrude=0.09)
    film.key(sock(hero), lambda t: 0.04 + 1.1 * sm(slow + 0.35, slow + 0.9, t)); film.key(sock(qm), lambda t: sm(word('s2', 'almost'), word('s2', 'nothing') - 0.2, t))
    beam = ghost('search', (1.0, 0.85, 0.6), 0.0, 'Z', 1.3); cone = prim('cone', beam, (0, 1.2 + 4.0, 0), (HALF, 0, 0), radius1=0.14, radius2=1.9, depth=8, vertices=64, end_fill_type='NOTHING', parent=s)
    film.key(sock(beam), lambda t: 0.45 * sm(slow, slow + 0.5, t)); sp = lamp('SPOT', (0, 1.3, 0), 900, (1, 0.9, 0.75), 0.1, angle=0.9, parent=s); sp.rotation_euler = (HALF, 0, 0)
    def go(t, f):
        k = sm(slow, slow + 1.5, t); a = t * 1.35
        p = Vector((lerp(0.9 * math.sin(a), -2.1, k), y(t) + lerp(0, -1.3, k), lerp(0.5 * math.sin(a * 1.3), -1.35, k)))
        d = Vector((lerp(0.9 * 1.35 * math.cos(a), 1.6, k), lerp(18, 5.8, k), lerp(0.0, 1.7, k)))
        put(s, f, p, quat=d.to_track_quat('Y', 'Z'), roll=lerp(-0.55 * math.sin(a + 0.4), 0, k))
        c = Vector((lerp(0.55 * math.sin(a - 0.5), 0.35, k), y(t) - lerp(6.0, 7.4, k), lerp(1.35, 0.25, k)))
        put(cam, f, c, Vector((lerp(0.4 * p.x, 0.3, k), y(t) + 8, lerp(0.1, 0.62, k))), roll=lerp(0.1 * math.sin(a), 0, k))
    film.do(go); cam.data.lens = 27; focus(cam, film, 0.35, lambda t: s.location.lerp(Vector((0, end + 5, 1)), sm(slow, slow + 0.8, t)))


# ================================================================== shot 3: the right direction
def shot3(cam, film):
    t0, t1 = T.SHOT[3]; snap = word('s3', 'into') - 0.1; tex = word('s3', 'texas'); feat = word('s3', 'feature'); D = 30.0
    world(False, (0.0002, 0.0004, 0.001)); s = ship(); g = np.random.default_rng(11)
    panels('floor', -15, True, (400, 400), (25, 120), 0.10, 2.6, -200); panels('ceiling', 17, False, (400, 400), (25, 120), 0.10, 2.6, -200)
    def inside(q, poly):
        x, y = poly[:, 0], poly[:, 1]; x2, y2 = np.roll(x, -1), np.roll(y, -1); c = (y > q[1]) != (y2 > q[1])
        return bool((c & (q[0] < (x2 - x) * (q[1] - y) / np.where(c, y2 - y, 1) + x)).sum() % 2)
    o = outline(TEXAS, 12.6) + [2.4, 0.4]; P = []
    while len(P) < 430:                                     # evenly spread over the state
        q = np.array([g.uniform(o[:, 0].min(), o[:, 0].max()), g.uniform(o[:, 1].min(), o[:, 1].max())])
        if inside(q, o) and all((q[0] - a[0]) ** 2 + (q[1] - a[1]) ** 2 > 0.30 for a in P[-400:]): P.append(q)
        elif g.random() < 0.0005: break
    closed = np.vstack([o, o[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))]; w = np.linspace(0, L[-1], 230, endpoint=False)
    edge = np.c_[np.interp(w, L, closed[:, 0]), np.interp(w, L, closed[:, 1])]; flat = np.vstack([P, edge]); n = len(flat)
    eye = np.array([0, -D, 0.0]); far = g.uniform(0.5, 1.62, n); pos = eye + (np.c_[flat[:, 0], np.zeros(n), flat[:, 1]] - eye) * far[:, None]
    # every dot sits at its own depth; only from "eye" do they line up
    away = Vector((math.sin(1.35) * D, -math.cos(1.35) * D, 9)); start = np.array(away) * 0.85
    under = ((abs(flat[:, 0] - 2.95) < 3.2) & (abs(flat[:, 1] - 0.55) < 1.0)).astype(float)      # dots that would sit behind the name
    m, nt = new_mat('dots'); hide = value(nt, 0, 'hide'); wave = value(nt, 0, 'wave'); dim = value(nt, 1, 'dim'); on = ramp(nt, mth(nt, 'SUBTRACT', wave, fac(nt, 'reach')), 0.0, 3.0)
    on = mth(nt, 'MULTIPLY', on, fac(nt, 'gold')); front = mth(nt, 'POWER', 2.718, mth(nt, 'MULTIPLY', mth(nt, 'POWER', mth(nt, 'DIVIDE', mth(nt, 'ABSOLUTE', mth(nt, 'SUBTRACT', wave, fac(nt, 'reach'))), 1.6), 2.0), -1.0))
    c = mix(nt, on, (0.13, 0.34, 0.75), GOLD); boost = value(nt, 1, 'boost')
    b = mth(nt, 'ADD', mth(nt, 'MULTIPLY', mth(nt, 'ADD', 0.12, mth(nt, 'MULTIPLY', fac(nt, 'rnd'), 0.55)), dim), mth(nt, 'ADD', mth(nt, 'MULTIPLY', on, boost), mth(nt, 'MULTIPLY', front, 1.2)))
    b = mth(nt, 'MULTIPLY', b, mth(nt, 'SUBTRACT', 1.0, mth(nt, 'MULTIPLY', hide, fac(nt, 'under')))); film.key(sock(m, 'hide'), lambda t: 0.94 * sm(tex - 0.2, tex + 0.05, t))
    out(nt, emission(nt, c, mth(nt, 'MULTIPLY', b, fogk(nt, 40, 110))))
    def reach(p): return np.linalg.norm(p - start, axis=1)
    scatter('texas dots', pos, 0.115 * far, m, dict(rnd=g.random(n), gold=np.ones(n), under=under, reach=reach(pos)), sub=2)
    q = np.c_[g.uniform(-55, 55, 3400), g.uniform(-50, 75, 3400), g.uniform(-14, 16, 3400)]; ang = np.linspace(0, 1.35, 60)
    track = np.c_[np.sin(ang) * D, -np.cos(ang) * D, ang / 1.35 * 9]; q = q[(np.linalg.norm(q[:, None] - track[None], axis=2).min(1) > 9)]
    k = D / (q[:, 1] + D + 1e-6); px, pz = q[:, 0] * k, q[:, 2] * k; q = q[~((q[:, 1] < 6) & (px > -5.5) & (px < 10) & (pz > -8) & (pz < 8))]
    scatter('dots', q, g.uniform(0.05, 0.17, len(q)), m, dict(rnd=g.random(len(q)) ** 2, gold=np.zeros(len(q)), reach=reach(q)), sub=2)
    film.key(sock(m, 'wave'), lambda t: lerp(-10, 95, sm(t0 + 0.3, t0 + 3.6, t))); film.key(sock(m, 'dim'), lambda t: 1 - 0.62 * sm(snap - 0.4, snap + 0.5, t))
    film.key(sock(m, 'boost'), lambda t: 2.0 + 5.0 * sm(snap - 0.1, snap + 0.12, t) - 4.2 * sm(snap + 0.15, snap + 1.1, t))
    # the outline and the solid shape that appear once the dots line up
    lm, nt = new_mat('line'); head = value(nt, 0, 'head'); pw = value(nt, 3, 'power'); out(nt, node(nt, 'ShaderNodeMixShader', {0: mth(nt, 'LESS_THAN', fac(nt, 'u'), head),
        1: node(nt, 'ShaderNodeBsdfTransparent').outputs[0], 2: emission(nt, GOLD, pw)}).outputs[0])
    ring = np.vstack([edge, edge[:1]]); v, t, u = tube(np.c_[ring[:, 0], np.zeros(len(ring)), ring[:, 1]], 0.045, 8); tri_mesh('outline', v, t, lm, dict(u=u))
    film.key(sock(lm, 'head'), lambda t: 1.01 * sm(snap - 0.05, tex, t)); film.key(sock(lm), lambda t: 2.4 + 3 * sm(tex - 0.1, tex + 0.1, t) - 2.6 * sm(tex + 0.1, tex + 1.2, t))
    body, nt = new_mat('texas glass'); pw = value(nt, 0, 'power'); see_through(body, nt, GOLD, pw)
    tri = state(TEXAS, 12.6, body, 0.02); tri.data.bevel_depth = 0; tri.location = (2.4, 0.05, 0.4); film.key(sock(body), lambda t: 0.10 * sm(tex - 0.05, tex + 0.15, t) - 0.035 * sm(tex + 0.2, tex + 1.2, t))
    near = lambda x, z, k=0.42: (x * k, -D + D * k, z * k)
    name = sign('name', (1.0, 0.88, 0.66), 2.6); a = text('TEXAS', 1.75 * 0.42, name, near(2.95, 0.55), extrude=0.05, spacing=1.12)
    tag = sign('tag', (0.70, 0.86, 1.0), 2.0); b = text('a feature: one idea', 0.85 * 0.42, tag, near(2.6, -6.9), extrude=0.03, spacing=1.05)
    film.key(sock(name), lambda t: 1.2 * sm(tex - 0.05, tex + 0.12, t)); film.key(sock(tag), lambda t: 1.0 * sm(feat, feat + 0.3, t))
    lamp('AREA', (0, -45, 25), 6000, (0.6, 0.75, 1), 20, look=(0, 0, 0)); prev = [None]
    def go(t, f):
        k = sm(t0 - 1.2, snap, t); k = 1 - (1 - k) ** 1.35; an = 1.35 * (1 - k)
        e = Vector((math.sin(an) * D, -math.cos(an) * D, 9 * (1 - k))); look = Vector((0, 0, 0)); put(cam, f, e, look)
        q = (look - e).to_track_quat('-Z', 'Y'); bob = 0.07 * math.sin(t * 1.9)
        side = vl((-2.55, -1.45 + bob, -8.2), (-3.55, -1.75 + bob, -8.6), sm(snap - 1, snap + 1, t)); p = e + q @ side
        aim = (vl((0, 0, 0), (2.4, 0, 0), k) - p).normalized(); tang = q @ Vector((-1, 0, 0)); sp = 0.9 * (sm(t0 - 1.2, t0 + 1, t) - sm(snap - 1.6, snap, t))
        put(s, f, p, quat=(aim + tang * sp * 0.8).to_track_quat('Y', 'Z'), roll=-0.5 * sp)
        for o_, z in ((a, tex - 0.06), (b, feat - 0.02)): put(o_, f, scale=lerp(0.86, 1, sm(z, z + 0.3, t)) if t > z else 0.0)
        cam.data.lens = lerp(33, 38, sm(snap, t1 + 1, t)); cam.data.keyframe_insert('lens', frame=f)
    film.do(go)


# ================================================================== shots 4 and 5: the circuit
DAL, TEX, CAP, ANS = Vector((-10.5, 1.5, 0)), Vector((-0.8, 5.0, 0)), Vector((1.6, -5.2, 0)), Vector((11, 0, 0))
CTR = 2.85
def walls():
    """The edges of the mind's own layers, rising behind the circuit like cliffs."""
    parts, glows = [], []
    x = np.linspace(-75, 75, 420)
    for i in range(9):
        z = -3 + i * 4.1; y = 20 + i * 1.2 + 4.5 * perlin(np.c_[x * 0.06, np.full(420, i * 0.13), np.full(420, 3.3)]) - 6 * np.exp(-((abs(x) - 42) / 16) ** 2)
        ring = np.vstack([np.c_[x, y], [[75, 60], [-75, 60]]]); parts.append(slab(ring, z, z + 2.5, (0, 45), 0.004))
        glows.append(slab(np.vstack([np.c_[x, y + 1.6], [[75, 60], [-75, 60]]]), z + 2.4, z + 4.2, (0, 45)))
    v, t, uv = join(parts); tri_mesh('cliffs', v, t, windows('cliff', (1.5, 5.0), (22, 80), fill=0.30, power=1.3), uv=uv)
    m, nt = new_mat('cliff glow'); n = node(nt, 'ShaderNodeTexNoise', {'Vector': node(nt, 'ShaderNodeTexCoord').outputs['Object'], 'Scale': 0.11, 'Detail': 3}).outputs[0]
    k = ramp(nt, n, 0.38, 0.7); out(nt, emission(nt, mix(nt, k, (0.5, 0.05, 0.015), (1, 0.33, 0.08)), mth(nt, 'MULTIPLY', mth(nt, 'ADD', 0.02, mth(nt, 'MULTIPLY', k, 0.30)), fogk(nt, 22, 85))))
    v, t, uv = join(glows); tri_mesh('cliff gaps', v, t, m)

class Node:
    """A stand with a ring of light, a beam, a name, and something floating above it."""
    def __init__(self, at, color, name, film, on, off=None, size=0.95):
        self.at = at; metal = pbr('stand', (0.045, 0.055, 0.075), 0.3, 0.85, 0.3); lv = lambda t: sm(on, on + 0.25, t) * (1 - (sm(off, off + 0.35, t) if off else 0))
        self.level = lv; self.ring = glow('ring', color, 0.2); self.beam = ghost('beam', color, 0, 'Z', 1.6); self.mat = lit('icon', color, 0.12); self.word = sign('word', tuple(0.75 * c + 0.25 for c in color), 2.4); self.level2 = None
        prim('cylinder', metal, at + Vector((0, 0, 0.22)), radius=1.85, depth=0.44, vertices=96, bevel=0.07); prim('cylinder', metal, at + Vector((0, 0, 0.55)), radius=1.35, depth=0.24, vertices=96, bevel=0.05)
        prim('torus', self.ring, at + Vector((0, 0, 0.47)), major_radius=1.6, minor_radius=0.05, major_segments=128); prim('torus', self.ring, at + Vector((0, 0, 0.68)), major_radius=1.12, minor_radius=0.03, major_segments=96)
        prim('cone', self.beam, at + Vector((0, 0, 2.55)), radius1=1.05, radius2=1.9, depth=3.7, vertices=96, end_fill_type='NOTHING')
        self.name = text(name, size, self.word, at + Vector((0, -2.35, 0.62)), extrude=0.05, spacing=1.06) if name else None
        self.lamp = lamp('POINT', at + Vector((0, -2.6, 4.4)), 0, tuple(0.6 * c + 0.4 for c in color), 0.7, shadow=False, shine=0.0); self.icon = empty('icon', at + Vector((0, 0, CTR)))
        any_ = lambda t: max(lv(t), self.level2(t) if self.level2 else 0)
        film.key(sock(self.ring), lambda t: 0.25 + 6 * any_(t)); film.key(sock(self.beam), lambda t: 0.03 + 0.24 * any_(t)); film.key(sock(self.mat), lv); film.key(sock(self.word), lambda t: 0.12 + 0.88 * lv(t))
        def l(t, f): self.lamp.data.energy = 380 * any_(t); self.lamp.data.keyframe_insert('energy', frame=f)
        film.do(l)

def pipe(a, b, ca, cb, film, runs, r=0.15, lift=2.1):
    """A glass pipe between two stands. runs = [(start, end, off, colour or None)]: a pulse leaves at start, arrives at end, goes out at off."""
    d = (b - a).normalized(); p0, p3 = a + d * 1.75 + Vector((0, 0, 0.6)), b - d * 1.75 + Vector((0, 0, 0.6)); p1, p2 = p0 + d * 1.2 + UP * lift, p3 - d * 1.2 + UP * lift
    P = [((1 - u) ** 3) * p0 + 3 * u * (1 - u) ** 2 * p1 + 3 * u * u * (1 - u) * p2 + u ** 3 * p3 for u in np.linspace(0, 1, 70)]
    m, nt = new_mat('pulse'); u = fac(nt, 'u'); head = value(nt, -1, 'head'); pw = value(nt, 0, 'power'); tm = value(nt, 0, 'time'); sw = value(nt, 0, 'swap')
    lit_ = mth(nt, 'LESS_THAN', u, head); dash = mth(nt, 'POWER', mth(nt, 'ADD', 0.5, mth(nt, 'MULTIPLY', mth(nt, 'SINE', mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', mth(nt, 'MULTIPLY', u, 5.0), tm), 6.283)), 0.5)), 3.0)
    hot = mth(nt, 'POWER', 2.718, mth(nt, 'MULTIPLY', mth(nt, 'POWER', mth(nt, 'DIVIDE', mth(nt, 'SUBTRACT', u, head), 0.05), 2.0), -1.0))
    c = mix(nt, mth(nt, 'POWER', u, 1.5), ca, cb); alt = next((x[3] for x in runs if x[3]), None)
    if alt: c = mix(nt, sw, c, mix(nt, mth(nt, 'POWER', u, 1.5), alt, cb))
    e = mth(nt, 'ADD', mth(nt, 'MULTIPLY', lit_, mth(nt, 'ADD', 1.0, mth(nt, 'MULTIPLY', dash, 4.0))), mth(nt, 'MULTIPLY', hot, 14.0))
    out(nt, emission(nt, c, mth(nt, 'ADD', 0.035, mth(nt, 'MULTIPLY', e, pw))))
    v, t, uu = tube(P, r * 0.62, 10); tri_mesh('pulse', v, t, m, dict(u=uu), smooth=True); v, t, uu = tube(P, r * 1.35, 16); tri_mesh('pipe', v, t, ghost('pipe', (0.45, 0.65, 1.0), 0.35, rim=True), smooth=True)
    def cur(t): return next((x for x in reversed(runs) if t >= x[0]), None)
    film.key(sock(m, 'head'), lambda t: -1.0 if not cur(t) else 1.25 * min(1, (t - cur(t)[0]) / (cur(t)[1] - cur(t)[0]) / 1.25) if t < cur(t)[1] else 1.25)
    film.key(sock(m), lambda t: 0.0 if not cur(t) else 1 - sm(cur(t)[2], cur(t)[2] + 0.4, t)); film.key(sock(m, 'time'), lambda t: t * 2.2); film.key(sock(m, 'swap'), lambda t: float(bool(cur(t) and cur(t)[3])))

def skyline(m, parent):
    g = np.random.default_rng(8)
    for x, y, w, h in ((-0.85, 0.2, 0.2, 1.1), (-0.42, 0.35, 0.23, 1.9), (0.02, 0.1, 0.21, 1.45), (0.42, 0.35, 0.24, 2.25), (0.0, -0.45, 0.24, 0.8), (-0.55, -0.35, 0.22, 0.95)):
        o = prim('cube', m, (x, y, -1.25 + h / 2), scale=(w, w, h / 2), size=2 * 0.86, bevel=0.025, parent=parent)
        prim('cube', m, (x, y, -1.25 + h * 0.93 + 0.06), scale=(w * 0.55, w * 0.55, 0.09), size=2, bevel=0.02, parent=parent)
    prim('cylinder', m, (0.95, -0.1, -0.45), radius=0.07, depth=1.6, parent=parent); prim('uv_sphere', m, (0.95, -0.1, 0.5), scale=(0.3,) * 3, parent=parent)
    prim('cube', m, (0, 0, -1.3), scale=(1.4, 0.85, 0.06), size=2, bevel=0.03, parent=parent)

def capitol(m, parent):
    P = dict(parent=parent); prim('cube', m, (0, 0, -1.2), scale=(1.45, 0.8, 0.1), size=2, bevel=0.03, **P); prim('cube', m, (0, 0, -0.85), scale=(1.3, 0.62, 0.25), size=2, bevel=0.03, **P)
    for i in range(7): prim('cylinder', m, (-1.08 + i * 0.36, -0.72, -0.85), radius=0.06, depth=0.52, vertices=20, **P)
    prim('cube', m, (0, -0.1, -0.55), scale=(1.36, 0.74, 0.05), size=2, bevel=0.02, **P); prim('cylinder', m, (0, 0, -0.18), radius=0.6, depth=0.66, vertices=48, **P)
    for i in range(16): a = i / 16 * 2 * math.pi; prim('cylinder', m, (0.7 * math.cos(a), 0.7 * math.sin(a), -0.18), radius=0.045, depth=0.62, vertices=12, **P)
    prim('cylinder', m, (0, 0, 0.18), radius=0.78, depth=0.08, vertices=48, **P); prim('uv_sphere', m, (0, 0, 0.2), scale=(0.66, 0.66, 0.78), **P)
    prim('cylinder', m, (0, 0, 1.06), radius=0.14, depth=0.3, vertices=24, **P); prim('cone', m, (0, 0, 1.4), radius1=0.12, radius2=0.0, depth=0.42, vertices=24, **P)

def chamber(film, dal, tex, cap, ans, off=None, back=None, flip=None):
    """The whole set. The arguments are the moments when each part lights up."""
    world(False, (0.0012, 0.0024, 0.006)); walls()
    panels('floor', 0, True, (170, 90), (25, 80), 0.0, 0.7, -45, (0.012, 0.016, 0.024), 0.16, 0.07)
    lamp('AREA', (-14, -16, 20), 2600, (0.7, 0.82, 1.0), 14, look=(0, 0, 0), shine=0.3); lamp('AREA', (18, 10, 14), 2200, (1.0, 0.55, 0.28), 10, look=(2, 0, 1), shine=0.15)
    n = numbers(150, lambda g, k: np.c_[g.uniform(-40, 40, k), g.uniform(9, 22, k), g.uniform(1, 24, k)], (0.25, 0.6), (15, 60), 9, 0.35, 20); film.key(sock(n, 'time'), lambda t: t)
    N = dict(dallas=Node(DAL, CORAL, 'DALLAS', film, dal), texas=Node(TEX, GOLD, 'TEXAS', film, tex, off), capital=Node(CAP, ICE, 'CAPITAL', film, cap), answer=Node(ANS, VIOLET, None, film, ans, off))
    skyline(N['dallas'].mat, N['dallas'].icon); capitol(N['capital'].mat, N['capital'].icon)
    N['star'] = state(TEXAS, 2.7, N['texas'].mat, 0.2, N['texas'].icon); end = 1e9
    after = back or end
    pipe(DAL, TEX, CORAL, GOLD, film, [(dal + 0.12, tex, off or end, None)]); pipe(TEX, ANS, GOLD, VIOLET, film, [(ans - 0.85, ans, off or end, None)] + ([(back, flip, end, GREEN)] if back else []))
    pipe(CAP, ANS, ICE, VIOLET, film, [(ans - 0.85, ans, end, None)])
    # the answer board: Austin on one side, Sacramento on the other
    hub = empty('board', ANS + Vector((0, 0, CTR))); face = pbr('board', (0.02, 0.022, 0.035), 0.22, 0.6, 0.8); frame = glow('frame', VIOLET, 0.3)
    prim('cube', face, scale=(3.15, 0.1, 0.92), size=2, bevel=0.06, parent=hub)
    for z in (-0.95, 0.95): prim('cube', frame, (0, 0, z), scale=(3.1, 0.05, 0.03), size=2, parent=hub)
    for x in (-3.17, 3.17): prim('cube', frame, (x, 0, 0), scale=(0.03, 0.05, 0.9), size=2, parent=hub)
    metal = pbr('post', (0.05, 0.06, 0.08), 0.3, 0.9)
    w1 = sign('austin', (0.80, 0.68, 1.0), 2.8); w2 = sign('sacramento', (0.40, 1.0, 0.55), 2.8)
    text('AUSTIN', 1.45, w1, (0, -0.14, 0), parent=hub, extrude=0.03, spacing=1.08); text('SACRAMENTO', 0.98, w2, (0, 0.14, 0), (HALF + math.pi, 0, 0), parent=hub, extrude=0.03, spacing=1.04)
    lv = N['answer'].level; lv2 = (lambda t: sm(flip, flip + 0.2, t)) if flip else (lambda t: 0.0)
    N['answer'].level2 = lv2; film.key(sock(w1), lv); film.key(sock(w2), lv2); film.key(sock(frame), lambda t: 0.3 + 5 * max(lv(t), lv2(t)))
    pl = sign('answer word', (0.62, 0.45, 1.0), 2.4); text('ANSWER', 0.8, pl, ANS + Vector((0, -2.35, 0.58)), extrude=0.05, spacing=1.06); film.key(sock(pl), lambda t: 0.12 + 0.88 * max(lv(t), lv2(t)))
    N['hub'] = hub
    def turn(t, f):
        for i, k in enumerate(('dallas', 'texas', 'capital')):
            o = N[k].icon; o.rotation_euler = (0, 0, 0.24 * math.sin(t * 0.9 + i)); o.keyframe_insert('rotation_euler', frame=f); put(o, f, N[k].at + UP * (CTR + 0.09 * math.sin(t * 1.7 + i * 2)))
        a = math.pi * sm(flip - 0.62, flip, t) if flip else 0.0; hub.rotation_euler = (a, 0, 0); hub.keyframe_insert('rotation_euler', frame=f)
    film.do(turn); return N

def shot4(cam, film):
    t0, t1 = T.SHOT[4]; dal = word('s4a', 'dallas', 1); tex = word('s4a', 'texas', 0); cap = word('s4a', 'capital', 1); ans = T.LINE['m1']; watch = word('s4a', 'watch')
    N = chamber(film, dal, tex, cap, ans); s = ship(); SX, SY, SZ = -1.0, 2.0, 9.6
    # the question, hanging in the air: the wording follows the prompt of the real experiment
    plain = sign('q', (0.74, 0.86, 1.0), 1.7); wc = sign('q capital', (0.22, 0.60, 1.0), 3.2); wd = sign('q dallas', (1.0, 0.20, 0.13), 3.6); items = []
    for z, row in ((0.95, (('The', plain, 'what\'s'), ('capital', wc, 'capital'), ('of the state', plain, 'of'))), (-0.95, (('containing', plain, 'that'), ('Dallas', wd, 'dallas'), ('is', plain, 'is'), ('...', plain, 'in')))):
        obs = [text(w, 1.55, m, align='LEFT', extrude=0.035) for w, m, _ in row]; bpy.context.view_layer.update(); wid = [o.dimensions.x for o in obs]; x = -(sum(wid) + 0.55 * (len(wid) - 1)) / 2
        for o, d, (_, _, cue) in zip(obs, wid, row): items.append((o, Vector((SX + x, SY, SZ + z)), word('s4a', cue) - 0.12, d)); x += d + 0.55
    gone = lambda t: 1 - sm(watch + 0.9, watch + 1.5, t)
    film.key(sock(plain), lambda t: 0.9 * gone(t)); film.key(sock(wc), lambda t: 0.25 + 1.1 * sm(word('s4a', 'capital') - 0.1, word('s4a', 'capital') + 0.15, t)); film.key(sock(wd), lambda t: 0.25 + 1.1 * sm(word('s4a', 'dallas') - 0.1, word('s4a', 'dallas') + 0.15, t))
    def words(t, f):
        for i, (o, p, cue, d) in enumerate(items):
            to = DAL + Vector((-1.4, -0.5, CTR)) if i == 4 else CAP + Vector((-1.4, -0.5, CTR)) if i == 1 else None; a, b = (watch + 0.1, dal + 0.05) if i == 4 else (watch + 1.0, watch + 1.9)
            k = sm(a, b, t) if to else 0; k = k * k; q = p.lerp(to, k) if to else p
            put(o, f, q, scale=0.0 if t < cue or k > 0.985 or gone(t) < 0.01 and not to else lerp(0.8, 1, sm(cue, cue + 0.2, t)) * lerp(1, 0.55, k))
    film.do(words)
    cp = [(t0, (-1.0, -17.5, 10.0)), (watch + 0.05, (-1.0, -15.6, 9.6)), (dal - 0.2, (-11.0, -11.0, 5.4)), (dal + 0.3, (-9.8, -10.6, 5.2)), (tex + 0.5, (-3.6, -9.6, 5.4)), (tex + 1.1, (-2.8, -9.8, 5.5)), (cap + 0.1, (0.6, -18.2, 8.6)), (cap + 0.9, (3.0, -18.0, 8.0)), (ans, (9.4, -12.4, 5.0)), (word('s4b', 'that') + 0.2, (9.0, -13.0, 5.4)), (word('s4b', 'circuit') - 0.1, (1.2, -24.5, 12.6)), (t1, (0.9, -25.6, 13.2))]
    lk = [(t0, (-1.0, 2, 9.35)), (watch + 0.05, (-1.0, 2, 9.35)), (dal - 0.2, (-10.0, 1.5, 2.3)), (dal + 0.3, (-9.0, 1.8, 2.3)), (tex + 0.5, (-1.4, 4.7, 2.3)), (tex + 1.1, (-0.9, 4.8, 2.3)), (cap + 0.1, (1.2, 0, 2.2)), (cap + 0.9, (3.0, 0, 2.2)), (ans, (10.6, 0, 2.5)), (word('s4b', 'that') + 0.2, (10.2, 0, 2.4)), (word('s4b', 'circuit') - 0.1, (0.5, 0.6, 1.5)), (t1, (0.5, 0.6, 1.5))]
    sp = [(t0 - 0.6, (-9.0, -10.5, 7.6)), (t0 + 1.3, (-4.6, -5.6, 7.35)), (watch, (-4.3, -5.0, 7.3)), (dal, (-12.6, 2.6, 5.9)), (tex + 0.4, (-4.8, 6.4, 5.6)), (cap, (-3.8, 7.2, 6.0)), (ans, (6.0, 5.5, 5.9)), (T.LINE['s4b'], (6.2, 5.2, 6.2)), (t1, (1.0, 8.2, 7.4))]
    def go(t, f):
        put(cam, f, path(cp, t), path(lk, t)); p, q = path(sp, t), path(sp, t + 0.12); v = q - p; k = min(1, v.length / 0.35)
        put(s, f, p + UP * 0.1 * math.sin(t * 2), quat=(vl(vl((0.42, 0.9, 0.16), (0.75, -0.55, -0.12), sm(watch, dal, t)), v.normalized() if v.length > 1e-4 else (1, 0, 0), k)).to_track_quat('Y', 'Z'), roll=-0.25 * k)
    film.do(go); cam.data.lens = 33; focus(cam, film, 0.13, lambda t: path(lk, t))

def shot5(cam, film):
    t0, t1 = T.SHOT[5]; out_ = word('s5', 'take'); cal = word('s5', 'put'); say = T.LINE['m2']; land = word('s5', 'california') + 0.35; back = word('s5', 'now') + 0.35
    N = chamber(film, -9, -8, -9, -7, out_ + 0.25, back, say); s = ship(); tx = N['texas']
    g = lit('california', GREEN); ca = state(CALIFORNIA, 2.8, g, 0.2); gw = sign('cal word', (0.35, 1.0, 0.5), 2.4); cw = text('CALIFORNIA', 0.86, gw, TEX + Vector((0, -2.35, 0.62)), extrude=0.05, spacing=1.04)
    gring = glow('gring', GREEN, 0); gbeam = ghost('gbeam', GREEN, 0, 'Z', 1.6); r1 = prim('torus', gring, TEX + Vector((0, 0, 0.475)), major_radius=1.6, minor_radius=0.054, major_segments=128); r2 = prim('torus', gring, TEX + Vector((0, 0, 0.685)), major_radius=1.12, minor_radius=0.034, major_segments=96)
    prim('cone', gbeam, TEX + Vector((0, 0, 2.55)), radius1=1.06, radius2=1.92, depth=3.7, vertices=96, end_fill_type='NOTHING'); gl = lamp('POINT', TEX + Vector((0, -2.6, 4.4)), 0, (0.45, 1.0, 0.6), 0.7, shadow=False, shine=0.0)
    lv = lambda t: sm(land - 0.1, land + 0.15, t); film.key(sock(g), lambda t: 0.35 + 0.65 * lv(t)); film.key(sock(gw), lv); film.key(sock(gring), lambda t: 6 * lv(t)); film.key(sock(gbeam), lambda t: 0.24 * lv(t))
    hover = TEX + Vector((0, 0.2, 8.1)); pull = ghost('pull', (0.55, 0.8, 1.0), 0, 'Z', 0.5); ray = prim('cone', pull, (0, 0, -2.9), radius1=1.75, radius2=0.25, depth=5.2, vertices=96, end_fill_type='NOTHING', parent=s)
    film.key(sock(pull), lambda t: 0.24 * sm(out_ - 0.35, out_, t) * (1 - sm(land + 0.1, land + 0.5, t)))
    def swap(t, f):
        gl.data.energy = 380 * lv(t); [put(r, f, scale=float(t > land - 0.1)) for r in (r1, r2)]; gl.data.keyframe_insert('energy', frame=f); up = sm(out_ + 0.02, out_ + 0.9, t); dn = sm(cal - 0.05, land, t); home = TEX + UP * CTR; high = hover - UP * 0.5
        put(N['star'], f, scale=lerp(1, 0.0, sm(0.4, 1, up))); N['star'].location = (0, 0, (high.z - home.z) * up); N['star'].keyframe_insert('location', frame=f)
        put(tx.name, f, scale=1 - sm(out_, out_ + 0.3, t)); put(cw, f, scale=sm(land - 0.15, land + 0.12, t))
        put(ca, f, high.lerp(home, dn) + UP * 0.09 * math.sin(t * 1.7), scale=sm(0, 0.4, dn)); ca.rotation_mode = 'XYZ'; ca.rotation_euler = (HALF, 0, 0.22 * math.sin(t * 0.9 + 1) + 2.2 * (1 - dn)); ca.keyframe_insert('rotation_euler', frame=f)
    film.do(swap)
    cp = [(t0, (-6.5, -13.0, 6.8)), (out_ - 0.3, (-3.4, -12.4, 6.3)), (land, (-3.0, -11.6, 5.9)), (back + 0.45, (-0.6, -18.4, 8.4)), (say - 0.15, (9.6, -12.6, 5.0)), (t1, (10.4, -11.2, 4.4))]
    lk = [(t0, (0.8, 3.4, 3.7)), (out_ - 0.3, (-0.5, 5.0, 4.0)), (land, (-0.2, 5.0, 3.6)), (back + 0.45, (4.3, 1.0, 2.0)), (say - 0.15, (10.6, 0, 2.5)), (t1, (10.9, 0, 2.45))]
    sp = [(t0 - 0.4, (-15, 9, 10.5)), (out_ - 0.9, tuple(hover)), (land + 0.3, tuple(hover)), (back + 0.9, (3.5, 6.5, 7.6)), (say, (5.6, 4.6, 5.8)), (t1, (6.4, 4.2, 5.6))]
    def go(t, f):
        put(cam, f, path(cp, t), path(lk, t)); p, q = path(sp, t), path(sp, t + 0.12); v = q - p; v.z *= 0.3; k = min(1, v.length / 0.4)
        put(s, f, p + UP * 0.07 * math.sin(t * 2), quat=vl((0.85, -0.5, 0), v.normalized() if v.length > 1e-4 else (1, 0, 0), k).to_track_quat('Y', 'Z'), roll=-0.2 * k)
    film.do(go); cam.data.lens = 33; focus(cam, film, 0.13, lambda t: path(lk, t))


# ================================================================== shot 6: the mind, readable at last
def shot6(cam, film):
    t0, t1 = T.SHOT[6][0], 60.0; world(); stars(); core = mind(); s = ship()
    lamp('SUN', (0, 0, 0), 2.6, (0.75, 0.87, 1.0), look=(0.55, 0.5, -0.62)); lamp('SUN', (0, 0, 0), 1.1, (1.0, 0.5, 0.25), look=(-0.7, -0.35, 0.3), shadow=False)
    film.key(sock(core, 'time'), lambda t: t * 0.12); film.key(sock(core), lambda t: 0.8)
    g = np.random.default_rng(21); cols = [CORAL, GOLD, ICE, VIOLET, GREEN]; arcs, balls = {i: [] for i in range(5)}, {i: [] for i in range(5)}
    for j in range(26):         # circuits lighting up all over it
        az = math.pi + g.uniform(-1.25, 1.25); z = g.uniform(-0.3, 0.52); st = 0.25 + g.random() * 4.2; prev = surface_point(az, z)
        for h in range(g.integers(2, 4)):
            az2 = az + g.uniform(0.14, 0.42) * g.choice([-1, 1]); z2 = float(np.clip(z + g.uniform(-0.05, 0.22), -0.36, 0.6)); k = int(g.integers(0, 5)); P = []
            for u in np.linspace(0, 1, 26): P.append(surface_point(lerp(az, az2, u), lerp(z, z2, u), out_=1.05 + 0.07 * math.sin(math.pi * u)))
            Q = np.array(P)
            for _ in range(60): Q[1:-1] = (Q[:-2] + Q[1:-1] * 2 + Q[2:]) / 4
            v, t, u = tube(Q, 0.34, 8)
            arcs[k].append((v, t, st + u * 0.6)); balls[k].append((prev, st)); st += 0.6; az, z, prev = az2, z2, P[-1]
        balls[k].append((prev, st))
    for k, c in enumerate(cols):
        m, nt = new_mat('circuit'); tm = value(nt, 0, 'time'); on = ramp(nt, mth(nt, 'SUBTRACT', tm, fac(nt, 'st')), 0.0, 0.08); fl = mth(nt, 'POWER', 2.718, mth(nt, 'MULTIPLY', mth(nt, 'ABSOLUTE', mth(nt, 'SUBTRACT', tm, fac(nt, 'st'))), -3.0))
        out(nt, node(nt, 'ShaderNodeMixShader', {0: on, 1: node(nt, 'ShaderNodeBsdfTransparent').outputs[0], 2: emission(nt, c, mth(nt, 'ADD', 3.2, mth(nt, 'MULTIPLY', fl, 9.0)))}).outputs[0]); film.key(sock(m, 'time'), lambda t: t - t0)
        if arcs[k]: v, t, st = join(arcs[k]); tri_mesh('arcs', v, t, m, dict(st=st), smooth=True)
        if balls[k]: scatter('balls', [b[0] for b in balls[k]], 1.5, m, dict(st=[b[1] for b in balls[k]]), sub=3)
    cp = [(t0, (-190, -42, 6)), (t0 + 3.5, (-318, -88, 3)), (t1, (-398, -114, 0))]
    mech = word('s6', 'mechanistic'); intp = word('s6', 'interpretability')
    w1 = sign('title', (1.0, 0.92, 0.8), 2.4); w2 = sign('title2', (1.0, 0.92, 0.8), 2.4)
    rig = empty('title', parent=cam); flat = (0, 0, 0)
    a = text('MECHANISTIC', 0.62, w1, (0, -1.72, -10), flat, spacing=1.12, parent=rig); b = text('INTERPRETABILITY', 0.62, w2, (0, -1.72, -10), flat, spacing=1.12, parent=rig)
    bpy.context.view_layer.update(); wa, wb = a.dimensions.x, b.dimensions.x; a.location.x = -(wa + wb + 0.34) / 2 + wa / 2; b.location.x = (wa + wb + 0.34) / 2 - wb / 2
    film.key(sock(w1), lambda t: 1.0 * sm(mech, mech + 0.3, t)); film.key(sock(w2), lambda t: 1.0 * sm(intp, intp + 0.3, t))
    sp = [(t0, (2, 1.0, -75)), (t0 + 2.0, (8.5, 3.4, -38)), (t0 + 4.4, (5.6, 2.0, -14)), (t0 + 6.0, (4.45, 1.95, -13.2)), (t1, (4.2, 2.1, -12.8))]
    def go(t, f):
        e = path(cp, t); put(cam, f, e, Vector((-8, 0, lerp(4, -20, sm(t0, t0 + 3, t))))); Q = (Vector((-8, 0, lerp(4, -20, sm(t0, t0 + 3, t)))) - e).to_track_quat('-Z', 'Y'); k = sm(t0 + 2.5, t0 + 5.5, t)
        put(s, f, e + Q @ (path(sp, t) + Vector((0, 0.08 * math.sin(t * 1.8), 0))), quat=(Q @ vl((0.12, 0.02, 1), (-0.85, 0.04, 0.55), k)).to_track_quat('Y', 'Z'), roll=0.3 * (1 - k))
        for o, z in ((a, mech), (b, intp)): put(o, f, scale=0.0 if t < z - 0.02 else lerp(0.93, 1, sm(z, z + 0.5, t)))
    film.do(go); cam.data.lens = 35
