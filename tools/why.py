"""Shots 7 to 11: why look inside an AI?"""
import math, os, wave
import bpy
import numpy as np
from mathutils import Vector
from kit import *
from scenes import *
import timing as T
word = T.word


def loudness(line):
    """How loud a recorded line is at a moment of the film, 0 to 1."""
    with wave.open(os.path.join(T.ROOT, 'audio', line + '.wav')) as w: x = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768; sr = w.getframerate()
    n = sr // 24; e = np.sqrt([np.mean(x[i * n:(i + 1) * n] ** 2) for i in range(len(x) // n)]); e = np.convolve(e / e.max(), [0.25, 0.5, 0.25], 'same'); t0 = T.LINE[line]
    return lambda t: float(e[int((t - t0) * 24)]) if 0 <= (t - t0) * 24 < len(e) else 0.0

def small_mind(at, scale, turn=0.0):
    """The whole mind, shrunk to stand on a table. Returns its holder and the glow inside it."""
    old = set(bpy.data.objects); core = mind(); hub = empty('small mind', at); hub.scale = (scale,) * 3; hub.rotation_euler = (0, 0, turn)
    for o in set(bpy.data.objects) - old - {hub}: o.parent = hub
    return hub, core

def board(at, words, color, film, on, size=1.45, wide=3.15, z=CTR):
    """A framed answer board on its stand's beam."""
    face = pbr('board', (0.02, 0.022, 0.035), 0.22, 0.6, 0.8); frame = glow('frame', color, 0.3); w = sign('board words', tuple(0.55 * c + 0.45 for c in color), 2.6); c = at + UP * z
    prim('cube', face, c, scale=(wide, 0.1, 0.92), size=2, bevel=0.06)
    for d in (-0.95, 0.95): prim('cube', frame, c + UP * d, scale=(wide - 0.05, 0.05, 0.03), size=2)
    for d in (-wide - 0.02, wide + 0.02): prim('cube', frame, c + Vector((d, 0, 0)), scale=(0.03, 0.05, 0.9), size=2)
    text(words, size, w, c + Vector((0, -0.14, 0)), extrude=0.03, spacing=1.06); lv = lambda t: sm(on, on + 0.2, t)
    film.key(sock(w), lv); film.key(sock(frame), lambda t: 0.3 + 5 * lv(t))

def pop(film, o, at, amount=0.75, size=1.0):
    """Hide something until its moment, then let it spring in."""
    def j(t, f): put(o, f, scale=0.0 if t < at else size * lerp(amount, 1, sm(at, at + 0.22, t)))
    film.do(j); return o


# ================================================================== shot 7: just ask it
def shot7(cam, film):
    t0, t1 = T.SHOT[7]; world(False, (0.0012, 0.0024, 0.006)); walls(); panels('floor', 0, True, (170, 90), (25, 80), 0.0, 0.7, -45, (0.012, 0.016, 0.024), 0.16, 0.07)
    lamp('AREA', (-14, -16, 20), 2600, (0.7, 0.82, 1.0), 14, look=(0, 0, 0), shine=0.3); lamp('AREA', (18, 10, 14), 2200, (1.0, 0.55, 0.28), 10, look=(2, 0, 1), shine=0.15)
    home = Vector((-4.6, 3.0, 0)); stand = Node(home, AMBER, 'THE AI', film, t0 - 5); stand.icon.location.z = -20; hub, core = small_mind(home + UP * 3.75, 0.027, -HALF); talk = loudness('m3'); s = ship()
    film.key(sock(core, 'time'), lambda t: t * 0.35); film.key(sock(core), lambda t: 0.75 + 0.15 * math.sin(t * 1.6) + 2.6 * talk(t))
    def breathe(t, f): hub.scale = (0.027 * (1 + 0.035 * talk(t)),) * 3; hub.keyframe_insert('scale', frame=f); put(hub, f, home + UP * (3.75 + 0.08 * math.sin(t * 1.3)))
    film.do(breathe)
    # the sum, set out as in school
    cool = sign('sum', (0.74, 0.86, 1.0), 2.0); ans = sign('sum answer', GREEN, 2.6); one = sign('carry', (1.0, 0.45, 0.10), 4.0); K = dict(face='consolab', extrude=0.04, align='RIGHT'); y, z = 2.0, 5.55; wd = [text('0' * n, 2.1, None, face='consolab') for n in (2, 3)]; bpy.context.view_layer.update(); cw = wd[1].dimensions.x - wd[0].dimensions.x; x = 5.9 + cw
    for o in wd: bpy.data.objects.remove(o)
    film.key(sock(cool), lambda t: 1.0); film.key(sock(ans), lambda t: 1.0)
    film.key(sock(one), lambda t: 0.8 + 0.8 * talk(t))
    a = text('36', 2.1, cool, (x, y, z), **K); b = text('+59', 2.1, cool, (x, y, z - 1.95), **K); r = text('95', 2.1, ans, (x, y, z - 4.15), **K); c = text('1', 1.15, one, (x - 1.5 * cw, y, z + 1.52), face='consolab', extrude=0.04)
    bar = prim('cube', glow('bar', (0.74, 0.86, 1.0), 1.6), (x - 1.5 * cw, y, z - 3.02), scale=(1.95, 0.04, 0.045), size=2)
    for o, cue in ((a, word('s7b', '36')), (b, word('s7b', 'plus')), (r, word('s7b', '95') - 0.05), (c, word('m3', 'carried'))): pop(film, o, cue)
    film.do(lambda t, f: put(bar, f, scale=(1.95 * sm(word('s7b', '95') - 0.5, word('s7b', '95') - 0.1, t), 0.04, 0.045)))
    q = T.LINE['s7b']; m = T.LINE['m3']
    cp = [(t0, (-13.6, -10.6, 3.2)), (q - 0.4, (-7.4, -11.2, 4.0)), (q + 2.6, (0.4, -15.2, 4.9)), (m - 0.2, (0.9, -14.4, 4.9)), (t1, (0.7, -12.9, 5.0))]
    lk = [(t0, (-4.4, 3, 3.3)), (q - 0.4, (-3.6, 3, 3.3)), (q + 2.6, (0.7, 2.4, 3.95)), (m - 0.2, (0.8, 2.4, 3.95)), (t1, (0.9, 2.4, 4.05))]
    sp = [(t0 - 1.0, (-9.6, -8.4, 2.0)), (t0 + 2.6, (-3.5, -3.4, 2.9)), (q - 0.2, (-3.3, -3.2, 3.0)), (q + 2.8, (-0.4, -3.6, 2.2)), (t1, (-0.2, -3.2, 2.35))]
    def go(t, f):
        put(cam, f, path(cp, t), path(lk, t)); p, e = path(sp, t), path(sp, t + 0.12); v = e - p; k = min(1, v.length / 0.35)
        put(s, f, p + UP * 0.08 * math.sin(t * 2), quat=vl((home + UP * 3.6 - p).normalized(), v.normalized() if v.length > 1e-4 else (1, 0, 0), k).to_track_quat('Y', 'Z'), roll=-0.2 * k)
    film.do(go); cam.data.lens = 33; focus(cam, film, 0.2, lambda t: path(lk, t))


# ================================================================== shot 8: what really happened inside
def shot8(cam, film):
    t0, t1 = T.SHOT[8]; IN, GUESS, DIGIT, OUT = Vector((-10.8, 0.4, 0)), Vector((-3.7, 5.4, 0)), Vector((3.7, -4.6, 0)), Vector((11.2, 0, 0))
    world(False, (0.0012, 0.0024, 0.006)); walls(); panels('floor', 0, True, (170, 90), (25, 80), 0.0, 0.7, -45, (0.012, 0.016, 0.024), 0.16, 0.07)
    lamp('AREA', (-14, -16, 20), 2600, (0.7, 0.82, 1.0), 14, look=(0, 0, 0), shine=0.3); lamp('AREA', (18, 10, 14), 2200, (1.0, 0.55, 0.28), 10, look=(2, 0, 1), shine=0.15)
    w = lambda x, n=0: word('s7c', x, n); g1, d1, done = w('rough'), w('last'), w('95'); s = ship()
    Node(IN, CORAL, 'QUESTION', film, t0 - 5, size=0.8).icon.location.z = -20; a = Node(GUESS, GOLD, 'ROUGH GUESS', film, g1, size=0.72); b = Node(DIGIT, ICE, 'LAST DIGIT', film, d1, size=0.8); Node(OUT, VIOLET, 'ANSWER', film, done, size=0.8)
    board(IN, '36 + 59', CORAL, film, t0 - 5, 1.25, 2.9); board(OUT, '95', VIOLET, film, done, 1.6, 2.2)
    pipe(IN, GUESS, CORAL, GOLD, film, [(w('one') - 0.05, g1, 1e9, None)]); pipe(IN, DIGIT, CORAL, ICE, film, [(w('another') - 0.1, d1, 1e9, None)])
    pipe(GUESS, OUT, GOLD, VIOLET, film, [(done - 1.05, done, 1e9, None)]); pipe(DIGIT, OUT, ICE, VIOLET, film, [(done - 1.05, done, 1e9, None)])
    # a guess is a blur; a digit is exact
    g = np.random.default_rng(3); p = g.normal(size=(420, 3)) * [0.62, 0.45, 0.5]; o = scatter('blur', p, g.uniform(0.03, 0.10, 420), a.mat, sub=2); o.parent = a.icon; o = text('5', 2.9, b.mat, (0, 0, 0), extrude=0.10, parent=b.icon)
    def turn(t, f):
        put(a.icon, f, GUESS + UP * CTR); a.icon.rotation_mode = 'XYZ'; a.icon.rotation_euler = (0.2 * math.sin(t), 0, t * 0.5); a.icon.keyframe_insert('rotation_euler', frame=f)
        b.icon.rotation_euler = (0, 0, 0.22 * math.sin(t * 0.9)); b.icon.keyframe_insert('rotation_euler', frame=f)
    film.do(turn)
    for words, at, c, cue in (('about 92', GUESS, (1.0, 0.66, 0.25), w('guess')), ('ends in 5', DIGIT, (0.45, 0.75, 1.0), w('digit'))):
        m = sign('value', c, 2.4); film.key(sock(m), lambda t: 1.0); pop(film, text(words, 0.95, m, at + UP * 5.15, extrude=0.03), cue)
    m = sign('claim', (1.0, 0.45, 0.10), 3.2); k0, k1 = w('seem') - 0.25, w('itself') + 0.4; claim = text('"...carried the 1..."', 1.9, m, (0.0, 7.0, 9.4), extrude=0.03); pop(film, claim, k0); film.key(sock(m), lambda t: 1 - 0.8 * sm(k1, k1 + 0.5, t))
    qm = sign('why', (1.0, 0.92, 0.8), 2.2); film.key(sock(qm), lambda t: 1.0); pop(film, text('?', 2.4, qm, (9.4, 7.0, 9.5), extrude=0.04), w('know'))
    cp = [(t0, (-15.5, -9.8, 5.0)), (w('one') - 0.2, (-11.2, -12.2, 5.6)), (g1 + 0.1, (-7.0, -10.4, 5.9)), (w('another') - 0.1, (-4.4, -12.4, 6.4)), (d1 + 0.1, (2.0, -15.4, 5.6)), (w('together') - 0.1, (4.2, -17.0, 6.8)), (done + 0.15, (8.6, -13.4, 5.2)), (w('and', 0) - 0.1, (8.4, -14.0, 5.5)), (w('seem'), (0.4, -24.0, 11.0)), (t1, (0.2, -25.0, 11.3))]
    lk = [(t0, (-10.2, 0.4, 2.5)), (w('one') - 0.2, (-8.6, 1.0, 2.5)), (g1 + 0.1, (-4.4, 5.0, 2.9)), (w('another') - 0.1, (-2.8, 3.4, 2.8)), (d1 + 0.1, (3.5, -4.4, 2.8)), (w('together') - 0.1, (5.2, -2.0, 2.6)), (done + 0.15, (10.4, 0, 2.5)), (w('and', 0) - 0.1, (10.0, 0, 2.6)), (w('seem'), (0.4, 1.2, 3.2)), (t1, (0.4, 1.2, 3.3))]
    sp = [(t0, (-14.5, 3.0, 4.3)), (w('one'), (-12.4, 5.0, 4.6)), (g1, (-9.0, 6.4, 5.2)), (w('another'), (-6.0, 8.4, 6.0)), (d1, (10.2, 3.2, 5.0)), (done, (6.4, 5.4, 5.2)), (w('seem'), (-9.6, 6.4, 7.6)), (t1, (-9.0, 6.2, 7.8))]
    def go(t, f):
        put(cam, f, path(cp, t), path(lk, t)); p, q = path(sp, t), path(sp, t + 0.12); v = q - p; k = min(1, v.length / 0.35)
        put(s, f, p + UP * 0.1 * math.sin(t * 2), quat=vl((0.75, -0.55, -0.12), v.normalized() if v.length > 1e-4 else (1, 0, 0), k).to_track_quat('Y', 'Z'), roll=-0.25 * k)
    film.do(go); cam.data.lens = 33; focus(cam, film, 0.16, lambda t: path(lk, t))


# ================================================================== shot 9: finding what is hidden
def shot9(cam, film):
    t0, t1 = T.SHOT[9]; world(False, (0.0010, 0.0022, 0.0055)); s = ship(); g = np.random.default_rng(17); w = lambda x: word('s8', x); A_, B_ = Vector((-7.2, 27, 0)), Vector((7.4, 33, 0))
    # a field of six-sided pillars, all calmly blue
    th = np.arange(6) / 6 * 2 * math.pi; rim = np.c_[np.cos(th), np.sin(th)]; base = np.vstack([np.c_[rim * 0.80, np.zeros(6)], np.c_[rim * 0.80, np.ones(6)], np.c_[rim * 0.66, np.ones(6)], [[0, 0, 1]]])
    tri = [(i, (i + 1) % 6, 6 + (i + 1) % 6) for i in range(6)] + [(i, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12 + (i + 1) % 6) for i in range(6)] + [(6 + i, 12 + (i + 1) % 6, 12 + i) for i in range(6)] + [(12 + i, 12 + (i + 1) % 6, 18) for i in range(6)]
    top = np.r_[np.zeros(12), np.ones(7)]; P = np.array([(i * 1.62 + (j % 2) * 0.81, j * 1.41 - 14) for j in range(70) for i in range(-30, 31)]); d = np.min([np.hypot(P[:, 0] - c.x, P[:, 1] - c.y) for c in (A_, B_)], 0); n = len(P)
    h = 0.5 + 1.0 * (perlin(np.c_[P * 0.11, np.full(n, 0.5)]) + 0.5) + 0.25 * g.random(n); h *= 0.3 + 0.7 * np.clip((d - 1.6) / 1.4, 0, 1); V = np.concatenate([base * [1, 1, 1]] * n).reshape(n, 19, 3); V[:, :, 2] *= h[:, None]; V[:, :, :2] += P[:, None]
    F = (np.array(tri)[None] + (np.arange(n) * 19)[:, None, None]).reshape(-1, 3); m, nt = new_mat('field'); px, py, pr = value(nt, 0, 'px'), value(nt, 0, 'py'), value(nt, 0, 'pr')
    dx, dy = mth(nt, 'SUBTRACT', fac(nt, 'cx'), px), mth(nt, 'SUBTRACT', fac(nt, 'cy'), py); r = mth(nt, 'SQRT', mth(nt, 'ADD', mth(nt, 'MULTIPLY', dx, dx), mth(nt, 'MULTIPLY', dy, dy))); inside_ = mth(nt, 'SUBTRACT', 1.0, ramp(nt, r, 3.2, 5.0))
    k = mth(nt, 'MULTIPLY', inside_, pr); tw = mth(nt, 'ADD', 0.05, mth(nt, 'MULTIPLY', mth(nt, 'POWER', fac(nt, 'rnd'), 3.0), 0.75)); c = mix(nt, k, (0.10, 0.36, 0.95), (1.0, 0.80, 0.50))
    e = mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', fac(nt, 'top'), mth(nt, 'ADD', tw, mth(nt, 'MULTIPLY', k, 0.55))), fogk(nt, 26, 74))
    out(nt, node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': (0.03, 0.04, 0.06), 'Metallic': 0.7, 'Roughness': 0.35, 'Emission Color': c, 'Emission Strength': e}).outputs[0])
    rep = lambda a: np.repeat(a, 19); tri_mesh('pillars', V.reshape(-1, 3), F, m, dict(cx=rep(P[:, 0]), cy=rep(P[:, 1]), rnd=rep(g.random(n)), top=np.tile(top, n)))
    panels('floor', -0.02, True, (200, 160), (30, 90), 0.0, 0.0, -40, (0.01, 0.013, 0.02), 0.3, 0.0); lamp('AREA', (-10, -8, 26), 3800, (0.55, 0.72, 1.0), 20, look=(0, 22, 0), shine=0.4); lamp('AREA', (16, 52, 20), 5200, (0.45, 0.6, 1.0), 16, look=(0, 28, 0), shine=0.6)
    num = numbers(260, lambda q, k: np.c_[q.uniform(-40, 40, k), q.uniform(38, 75, k), q.uniform(3, 26, k)], (0.3, 0.8), (30, 80), 9, 0.5, 20); film.key(sock(num, 'time'), lambda t: t)
    # two things that should not be there
    bv, bt = ico(2); spike = bv * np.where(np.arange(len(bv)) < 12, 1.95, 0.92)[:, None]; cues = (w('made'), w('hidden')); harm = w('before') + 0.1
    for i, (at, words, cue) in enumerate(((A_, 'MADE-UP ANSWER', cues[0]), (B_, 'HIDDEN GOAL', cues[1]))):
        red = lit('red', (1.0, 0.07, 0.04), 0.03, 0.2, 0.8); film.key(sock(red), lambda t, cue=cue: sm(cue - 0.1, cue + 0.15, t) * (1 - 0.55 * sm(harm, harm + 0.8, t))); o = tri_mesh('thorn', spike * 0.92, bt, red); L = lamp('POINT', at + Vector((0, -2.5, 4.0)), 0, (1, 0.2, 0.12), 0.7, shadow=False, shine=0)
        def j(t, f, o=o, at=at, i=i, cue=cue, L=L): put(o, f, at + UP * (2.6 + 0.12 * math.sin(t * 2 + i)), scale=0.0 if t < cue - 0.12 else lerp(0.4, 1, sm(cue - 0.12, cue + 0.2, t))); o.rotation_mode = 'XYZ'; o.rotation_euler = (t * 0.4 + i, 0.3, t * 0.7); o.keyframe_insert('rotation_euler', frame=f); L.data.energy = 520 * sm(cue - 0.1, cue + 0.15, t); L.data.keyframe_insert('energy', frame=f)
        film.do(j); nm = sign('found', (1.0, 0.42, 0.34), 2.6); film.key(sock(nm), lambda t: 1.0); pop(film, text(words, 1.15, nm, at + Vector((0, -0.5, 5.75)), extrude=0.04, spacing=1.05), cue + 0.05)
        safe = ghost('shield', (0.35, 0.8, 1.0), 0, rim=True); dome = prim('uv_sphere', safe, at + UP * 2.6, segments=96, ring_count=48); ring = glow('shield ring', (0.35, 0.8, 1.0), 0); prim('torus', ring, at + UP * 0.95, major_radius=2.15, minor_radius=0.07, major_segments=96)
        film.key(sock(safe), lambda t, i=i: 1.5 * sm(harm + i * 0.2, harm + 0.35 + i * 0.2, t)); film.key(sock(ring), lambda t, i=i: 6 * sm(harm + i * 0.2, harm + 0.35 + i * 0.2, t)); film.do(lambda t, f, d=dome, i=i: put(d, f, scale=2.45 * sm(harm + i * 0.2, harm + 0.45 + i * 0.2, t)))
    beam = ghost('scan', (1.0, 0.86, 0.62), 0, 'Z', 0.35); ray = prim('cone', beam, vertices=96, radius1=1, radius2=0.03, depth=1, end_fill_type='NOTHING'); start = w('looking') - 0.3; film.key(sock(beam), lambda t: 0.16 * sm(start, start + 0.5, t))
    aim = [(t0, (0, 14, 0)), (start, (-1, 17, 0)), (w('help'), (4.5, 22, 0)), (cues[0] - 0.05, tuple(A_)), (cues[0] + 0.55, tuple(A_)), (cues[1], tuple(B_)), (t1, tuple(B_))]
    for name, fn in (('px', lambda t: path(aim, t).x), ('py', lambda t: path(aim, t).y), ('pr', lambda t: sm(start, start + 0.5, t))): film.key(sock(m, name), fn)
    sp = [(t0 - 1.7, (-7.0, -6.0, 5.6)), (start, (-0.6, 8.0, 7.6)), (cues[0], (-1.6, 15.0, 8.2)), (cues[1], (1.0, 17.4, 8.6)), (t1, (0.8, 17.8, 8.9))]
    cp = [(t0, (0.5, -13.5, 7.4)), (start, (0.4, -1.5, 9.4)), (cues[0], (0.0, 4.6, 9.0)), (t1, (0.2, 6.4, 8.8))]; lk = [(t0, (0, 12, 2.4)), (start, (0, 21, 2.6)), (cues[0], (0.1, 29, 3.7)), (t1, (0.1, 30, 4.0))]
    def go(t, f):
        put(cam, f, path(cp, t), path(lk, t)); p, q, a = path(sp, t) + UP * 0.1 * math.sin(t * 2), path(sp, t + 0.12), path(aim, t); v = (q - p); v.z = 0; look = (a + UP * 1.5 - p).normalized(); d_ = vl((0, 1, 0), look, 0.45 * sm(start, start + 0.5, t))
        put(s, f, p, quat=(d_ + 0.15 * v).to_track_quat('Y', 'Z'), roll=0.12 * math.sin(t * 0.9)); nose = p + d_.normalized() * 1.1; L = nose - a; put(ray, f, (nose + a) / 2, quat=L.to_track_quat('Z', 'Y'), scale=(4.1, 4.1, L.length))
    film.do(go); cam.data.lens = 32


# ================================================================== shot 10: learning from it
def lathe(profile, n=48):
    p = np.array(profile, float); th = np.arange(n) / n * 2 * math.pi; k = len(p); v = np.stack([p[:, :1] * np.cos(th), p[:, :1] * np.sin(th), np.repeat(p[:, 1:], n, 1)], 2).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel(); q = (j + 1) % n; return v, np.concatenate([np.c_[i * n + j, i * n + q, (i + 1) * n + q], np.c_[i * n + j, (i + 1) * n + q, (i + 1) * n + j]])
FOOT = [(0, 0), (0.62, 0), (0.64, 0.10), (0.60, 0.20), (0.50, 0.26), (0.52, 0.32), (0.40, 0.42)]
CHESS = dict(pawn=FOOT + [(0.22, 0.70), (0.18, 0.95), (0.30, 1.02), (0.18, 1.08), (0.28, 1.22), (0.30, 1.36), (0.24, 1.50), (0.12, 1.60), (0, 1.62)],
    rook=FOOT + [(0.30, 0.75), (0.28, 1.25), (0.42, 1.38), (0.42, 1.72), (0.30, 1.72), (0.30, 1.58), (0, 1.58)],
    bishop=FOOT + [(0.24, 0.85), (0.19, 1.30), (0.34, 1.38), (0.20, 1.46), (0.30, 1.66), (0.28, 1.86), (0.16, 2.06), (0.06, 2.14), (0.09, 2.22), (0, 2.30)],
    queen=FOOT + [(0.28, 0.95), (0.21, 1.60), (0.38, 1.70), (0.22, 1.78), (0.30, 2.05), (0.42, 2.26), (0.30, 2.24), (0.14, 2.36), (0.10, 2.48), (0, 2.52)],
    king=FOOT + [(0.29, 0.95), (0.22, 1.70), (0.40, 1.80), (0.24, 1.88), (0.32, 2.20), (0.36, 2.34), (0.10, 2.42), (0, 2.44)])

def shot10(cam, film):
    t0, t1 = T.SHOT[10]; w = lambda x: word('s9', x); world(False, (0.0012, 0.0024, 0.006)); walls(); s = ship(); sq = lambda x, y: Vector(((x - 3.5) * 2, (y - 3.5) * 2, 0))
    light, dark = pbr('light square', (0.30, 0.34, 0.40), 0.18, 0.2, 0.8), pbr('dark square', (0.012, 0.016, 0.026), 0.14, 0.5, 0.8); edge = glow('edge', AMBER, 3.0)
    for x in range(8):
        for y in range(8): prim('cube', light if (x + y) % 2 else dark, sq(x, y) - UP * 0.15, scale=(0.985, 0.985, 0.15), size=2, bevel=0.03)
    prim('cube', pbr('rim', (0.03, 0.035, 0.05), 0.3, 0.8), (0, 0, -0.36), scale=(8.5, 8.5, 0.2), size=2, bevel=0.08)
    for a in range(4): prim('cube', edge, (8.2 * math.cos(a * HALF), 8.2 * math.sin(a * HALF), -0.12), (0, 0, a * HALF), (0.05, 8.2, 0.05), size=2)
    white, black = pbr('ivory', (0.86, 0.84, 0.80), 0.25, 0.0, 0.7), pbr('ebony', (0.022, 0.026, 0.04), 0.2, 0.5, 0.9); hero = lit('hero piece', GOLD, 0.3, 0.2, 1.3)
    geo = {k: lathe(p) for k, p in CHESS.items()}
    def piece(kind, x, y, m):
        if kind == 'knight':
            v, t = lathe(FOOT + [(0.34, 0.50), (0, 0.52)]); o = tri_mesh('knight', v, t, m, smooth=True); o.location = sq(x, y); c = bpy.data.curves.new('head', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = 0.13; c.bevel_depth = 0.06; c.bevel_resolution = 3
            q = [(-0.30, 0.45), (0.30, 0.45), (0.30, 0.80), (0.14, 1.10), (0.20, 1.26), (0.46, 1.22), (0.54, 1.36), (0.34, 1.72), (0.12, 1.90), (0.06, 2.06), (-0.06, 1.90), (-0.28, 1.62), (-0.38, 1.10)]; sp = c.splines.new('POLY'); sp.points.add(len(q) - 1)
            for a, b in zip(sp.points, q): a.co = (*b, 0, 1)
            sp.use_cyclic_u = True; h = link(bpy.data.objects.new('head', c)); h.rotation_euler = (HALF, 0, HALF if m is white else -HALF); h.location = sq(x, y); c.materials.append(m); return o
        o = tri_mesh(kind, *geo[kind], m, smooth=True); o.location = sq(x, y)
        if kind == 'king':
            for sc in ((0.05, 0.05, 0.2), (0.15, 0.05, 0.05)): prim('cube', m, (0, 0, 2.62), scale=sc, size=2, bevel=0.015, parent=o)
        return o
    for k, x, y in (('king', 6, 0), ('rook', 5, 0), ('rook', 3, 0), ('queen', 2, 1), ('pawn', 5, 1), ('pawn', 6, 1), ('pawn', 7, 1), ('pawn', 0, 1), ('pawn', 1, 2), ('knight', 5, 2), ('pawn', 4, 3)): piece(k, x, y, white)
    for k, x, y in (('king', 6, 7), ('rook', 5, 7), ('rook', 0, 7), ('queen', 2, 6), ('pawn', 5, 6), ('pawn', 6, 6), ('pawn', 7, 5), ('pawn', 0, 6), ('pawn', 1, 5), ('knight', 3, 6), ('bishop', 1, 6), ('pawn', 4, 5)): piece(k, x, y, black)
    star = piece('bishop', 1, 1, hero); A0, A1 = sq(1, 1), sq(6, 6); A1 = sq(3, 3)
    lamp('AREA', (-13, -12, 17), 2600, (0.72, 0.84, 1.0), 9, look=(0, 0, 0)); lamp('AREA', (14, 12, 12), 2600, (1.0, 0.55, 0.28), 9, look=(0, 0, 0)); num = numbers(150, lambda g, k: np.c_[g.uniform(-40, 40, k), g.uniform(12, 24, k), g.uniform(-6, 24, k)], (0.25, 0.6), (15, 60), 9, 0.35, 20); film.key(sock(num, 'time'), lambda t: t)
    # the idea: a cloud of lights from inside the machine, which reaches down to the board
    g = np.random.default_rng(6); dots = g.normal(size=(520, 3)); dots *= (g.random(520) ** 0.33 * 1.7 / np.linalg.norm(dots, axis=1))[:, None]; dm = glow('idea', GOLD, 1.0); cloud = scatter('idea', dots, g.uniform(0.02, 0.075, 520), dm, sub=2); C = Vector((-0.8, 2.0, 6.0)); new, go_ = w('new'), w('found')
    film.key(sock(dm), lambda t: 0.8 + 4.2 * sm(new - 0.3, new + 0.1, t)); film.do(lambda t, f: put(cloud, f, C + UP * 0.12 * math.sin(t * 1.4), quat=Quaternion((0.3, 0.2, 1), t * 0.55), scale=0.8 + 0.2 * sm(new - 0.3, new + 0.2, t)))
    ends = [(A0 + UP * 1.6, new, 0.06), (A1 + UP * 0.1, new + 0.25, 0.06), (sq(5, 5) + UP * 0.1, new + 0.4, 0.035), (sq(6, 6) + UP * 1.7, new + 0.55, 0.035)]
    for e, cue, r in ends:
        m1 = C + (e - C) * 0.35 + UP * 1.6; P = [((1 - u) ** 2) * C + 2 * u * (1 - u) * m1 + u * u * e for u in np.linspace(0, 1, 50)]; v, t, u = tube(P, r, 10); m, nt = new_mat('thread'); hd = value(nt, 0, 'head'); out(nt, node(nt, 'ShaderNodeMixShader', {0: mth(nt, 'LESS_THAN', fac(nt, 'u'), hd), 1: node(nt, 'ShaderNodeBsdfTransparent').outputs[0], 2: emission(nt, GOLD, 4.0)}).outputs[0])
        tri_mesh('thread', v, t, m, dict(u=u), smooth=True); film.key(sock(m, 'head'), lambda t, cue=cue: 1.01 * sm(cue, cue + 0.5, t))
    glowsq = []
    for i, (x, y) in enumerate(((2, 2), (3, 3), (4, 4), (5, 5), (6, 6))): m = ghost('step', GOLD, 0, 'Z', 0.6); o = prim('cube', m, sq(x, y) + UP * 0.07, scale=(0.94, 0.94, 0.06), size=2); film.key(sock(m), lambda t, i=i: (0.9 if i < 2 else 0.45) * sm(new + 0.3 + i * 0.09, new + 0.5 + i * 0.09, t))
    film.key(sock(hero), lambda t: 0.25 + 0.75 * sm(new, new + 0.3, t)); film.do(lambda t, f: put(star, f, A0.lerp(A1, sm(go_, go_ + 0.85, t)) + UP * 0.55 * math.sin(math.pi * sm(go_, go_ + 0.85, t))))
    cp = [(t0, (-13.0, -14.2, 4.0)), (w('grandmasters'), (-10.8, -15.6, 5.4)), (new, (-8.6, -16.4, 6.6)), (t1, (-5.4, -15.4, 7.2))]; lk = [(t0, (-1.6, -0.4, 2.3)), (w('grandmasters'), (-1.6, -0.2, 2.3)), (new, (-1.4, 0.0, 2.6)), (t1, (-1.1, 0.0, 3.0))]
    sp = [(t0, (10.5, 6.5, 5.6)), (w('grandmasters'), (7.4, 5.6, 5.9)), (t1, (6.2, 5.2, 6.4))]
    def fly(t, f): put(cam, f, path(cp, t), path(lk, t)); p = path(sp, t); put(s, f, p + UP * 0.1 * math.sin(t * 2), quat=(Vector((-1.6, -1.6, 1.0)) - p).to_track_quat('Y', 'Z'))
    film.do(fly); cam.data.lens = 33; focus(cam, film, 0.22, lambda t: path(lk, t))


# ================================================================== shot 11: many minds
def shot11(cam, film):
    t0, t1 = T.SHOT[11]; world(); stars(); old = set(bpy.data.objects); core = mind(); first = [o for o in bpy.data.objects if o not in old]; s = ship(); g = np.random.default_rng(12)
    lamp('SUN', (0, 0, 0), 2.6, (0.75, 0.87, 1.0), look=(0.55, 0.5, -0.62)); lamp('SUN', (0, 0, 0), 1.1, (1.0, 0.5, 0.25), look=(-0.7, -0.35, 0.3), shadow=False); film.key(sock(core, 'time'), lambda t: t * 0.12)
    cp = [(t0, (-240, -60, 26)), (t0 + 4.0, (-470, -130, 92)), (t1, (-620, -170, 128))]; look = [(t0, (0, 6, 0)), (t0 + 4.0, (300, 20, 0)), (t1, (420, 20, -30))]
    spots, views = [((0, 0, 0), 0.4, 1.0)], []
    for u in (t0 + 4.0, t1): c = path(cp, u); views.append((c, (path(look, u) - c).to_track_quat('-Z', 'Y').inverted()))
    def seen(p, k):
        out_ = []
        for c, q in views: v = q @ (Vector(p) - c); z = max(1.0, -v.z); out_.append((v.x / z, v.y / z, 112 * k / z))
        return out_
    taken = [seen(*[spots[0][i] for i in (0, 2)])]
    for _ in range(6000):
        if len(spots) > 17: break
        d = g.uniform(350, 2300); p = (d * 1.0 - 100, g.uniform(-1, 1) * d * 0.62, g.uniform(-0.36, 0.5) * d * 0.7); k = g.uniform(0.95, 1.5); e = seen(p, k); x, y, r = e[-1]
        if abs(x) < 0.36 + r and y - r < -0.17 or abs(x) > 0.62 or any(math.hypot(m[0] - n[0], m[1] - n[1]) < m[2] + n[2] for f in taken for m, n in zip(e, f)): continue
        spots.append((p, g.uniform(-3, 3), k)); taken.append(e)
    print('minds:', len(spots))
    for i, (p, a, k) in enumerate(spots):
        h = empty('mind %d' % i, p); h.rotation_euler = (0, 0, a); h.scale = (k,) * 3
        for o in first:
            q = o if i == 0 else link(bpy.data.objects.new(o.name, o.data)); q.parent = h
    know = word('s10', 'know'); credit = T.LINE['s10'] + T.W['s10']['length'] + 0.25; rig = empty('title', parent=cam); flat = (0, 0, 0); a = sign('title', (1.0, 0.92, 0.8), 2.4); b = sign('credit', (0.70, 0.84, 1.0), 1.2)
    o1 = text('INSIDE THE MIND', 0.86, a, (0, -1.45, -10), flat, spacing=1.14, parent=rig); o2 = text('The research is real:  Dallas and the sum, Claude 3.5 Haiku (Anthropic, 2025)   |   Chess ideas, AlphaZero (Schut and others, 2023)', 0.158, b, (0, -2.22, -10), flat, extrude=0, spacing=1.05, parent=rig); o3 = text('Voices: AI-generated, OpenAI', 0.158, b, (0, -2.50, -10), flat, extrude=0, spacing=1.05, parent=rig)
    film.key(sock(a), lambda t: sm(know, know + 0.4, t)); film.key(sock(b), lambda t: sm(credit, credit + 0.4, t))
    sp = [(t0, (-2.4, -0.4, -9)), (t0 + 2.4, (-2.0, 0.6, -14)), (t0 + 5.0, (-0.2, 1.2, -36)), (t1, (0.9, 1.35, -95))]
    def go(t, f):
        c, l = path(cp, t), path(look, t); Q = (l - c).to_track_quat('-Z', 'Y'); put(cam, f, c, quat=Q); p, q = path(sp, t), path(sp, t + 0.1); d = (q - p) + Vector((0, 0, -0.6)); put(s, f, c + Q @ (p + Vector((0, 0.06 * math.sin(t * 2), 0))), quat=(Q @ d).to_track_quat('Y', 'Z'), roll=0.22 * math.sin(t * 0.8))
        for o, z in ((o1, know), (o2, credit), (o3, credit)): put(o, f, scale=0.0 if t < z - 0.02 else lerp(0.93, 1, sm(z, z + 0.5, t)))
    film.do(go); cam.data.lens = 35
