"""The second part of the soundtrack: "why look inside?" and "the making of". Runs inside sound.py and uses its instruments."""
Eb3, Cs4, Cs3, E3, B2, Fs2 = 51, 61, 49, 52, 47, 42
def tick(f=5200, dur=0.03, seed=1): n = int(dur * SR); return filt(np.random.default_rng(seed).normal(size=n), f * 0.7, min(f * 1.5, 20000)) * np.exp(-np.arange(n) / n * 5) * 0.5
def clack(f=900, dur=0.09, seed=2): n = int(dur * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + 0.4 * tick(f * 3, dur, seed)[:n]) * 0.8
def swish(t, d, f0, f1, g, p=(-0.4, 0.4), seed=0, w=0.3): x = sweep(d, f0, f1, 0.5, None, seed + int(t * 10)); hit(pan(x, np.linspace(*p, len(x))), t, g, 0, w)
def chime(t, notes, g=0.09, gap=0.05, dur=3.0, p0=-0.4, p1=0.4):
    for i, q in enumerate(notes): hit(bell(q, dur), t + i * gap, g, p0 + (p1 - p0) * i / max(1, len(notes) - 1), 0.9)

# ============================================================ why look inside?
S = {k: v[0] for k, v in T.SHOT.items()}; w = lambda l: (lambda x, n=0: word(l, x, n))
# just ask it
a, b, c = w('s7a'), w('s7b'), w('m3'); rumble(S[7] - 0.4, S[9] + 0.3, 0.07, 35, 140, 0.8, 0.5, 51); swish(S[7] - 0.35, 1.5, 250, 800, 0.15, (0.7, 0.3))
chord(S[7] - 0.6, T.LINE['s7b'] - S[7] + 1.4, [D2, A2, D3, F3, C4, E4], 0.12, a=0.8, r=1.2, bright=1300); chord(T.LINE['s7b'] - 0.2, 7.6, [Bb2 - 12, F2, D3, A3, C4], 0.11, a=0.8, r=1.0, bright=1500); chord(T.LINE['s7d'] - 0.2, 5.4, [G2, D3, Bb2 + 12, F3 + 12], 0.11, a=0.5, r=1.4, bright=1300)
pulse_bed(T.LINE['s7b'], T.LINE['s7d'] + 1.6, [D3, F3, A3, F3, C4, A3, F3, A3], 0.07); chime(a('inside'), (A4, D5), 0.06, 0.1)
for t, q in ((b('36'), D4), (b('plus'), F4)): hit(bell(q, 2.2), t, 0.14, 0.4, 0.8); hit(clack(500), t, 0.12, 0.4, 0.3)
chime(b('95') - 0.05, (A4, D5, F4 + 12), 0.10, 0.06); hit(bell(Bb2 + 24, 3.0), c('carried'), 0.13, 0.4, 0.9); hit(thump(90, 40, 0.7), T.LINE['m3'], 0.2, -0.3, 0.3)
# two paths at once
a = w('s7c'); g1, d1, done, seem = a('rough'), a('last'), a('95'), a('seem'); swish(S[8] - 0.3, 1.1, 300, 900, 0.14, (-0.6, 0.0))
chord(S[8] - 0.1, g1 - S[8] + 0.8, [D2, A2, D3, E4], 0.10, a=0.6, r=0.9, bright=1200); zap(a('one') - 0.05, g1, -0.6, -0.2, D4); light(g1, Fs4, -0.2)
pulse_bed(g1 + 0.1, done - 1.1, [D3, Fs3, A3, Fs3], 0.075); zap(a('worked') + 0.25, d1, -0.4, 0.2, A4); light(d1, A4, 0.2)
for i, t in enumerate(np.arange(d1 + 0.1, done - 0.2, 0.125)): x = pan(filt(pluck([A4, D5, E5, D5][i % 4], 0.2), 600, 5000), 0.4); add(music, x, t, 0.055); add(wet, x, t, 0.03)
chord(g1 - 0.1, done - g1 + 0.3, [G2, D3, G3, B3], 0.10, a=0.6, r=0.5, bright=1600); zap(done - 1.05, done, -0.2, 0.6, Fs4)
for q in (D4, Fs4, A4, D5): hit(bell(q, 3.0), done, 0.10, 0.4, 0.9)
hit(thump(110, 45, 0.8), done, 0.26, 0.2, 0.3); chord(done, 2.6, [D2, A2, D3, Fs3, A3], 0.14, a=0.1, r=1.2, bright=2000); chord(seem - 0.9, S[9] - seem + 1.8, [Bb2 - 12, F2, D3, E3 + 12, A3], 0.12, a=0.8, r=1.2, bright=1200); chime(a('know') + 0.05, (E5, D6), 0.045, 0.14)
# hidden things
a = w('s8'); rumble(S[9], S[10] + 0.2, 0.12, 30, 110, 0.6, 0.5, 52); start = a('looking') - 0.3; m1, m2, safe = a('made'), a('hidden'), a('before') + 0.1
chord(S[9] - 0.2, start - S[9] + 0.9, [D2, A2, D3, Eb3 + 12], 0.10, a=0.6, r=0.8, bright=900); chord(start, safe - start + 0.3, [D2, A2, C3, F3, E4], 0.11, a=0.8, r=0.5, bright=1200)
for i, t in enumerate(np.arange(S[9] + 0.5, safe - 0.1, 0.5)): add(music, pan(bass(D2 - 12, 0.3), 0), t, 0.20 if i % 2 == 0 else 0.11)
swish(start, m1 - start, 400, 1500, 0.10, (0.1, -0.4), 3, 0.6)
for t, p in ((m1, -0.4), (m2, 0.4)):
    for q in (D4, Eb3 + 12, A4 - 1): hit(bell(q, 2.0), t, 0.085, p, 0.8)
    hit(thump(70, 32, 0.9), t, 0.30, p, 0.3); hit(filt(tone_glide(0.5, 210, 140), None, 1400) * env(int(0.5 * SR), 0.01, 0.35), t, 0.07, p, 0.5)
swish(m1 + 0.5, m2 - m1 - 0.5, 700, 1200, 0.08, (-0.4, 0.4), 4, 0.5)
for k, p in ((0, -0.4), (0.2, 0.4)): chime(safe + k, (D4, A4, D5, Fs5), 0.07, 0.05, 2.6, p, p); swish(safe + k, 0.6, 500, 2400, 0.07, (p, p), 5)
chord(safe, S[10] - safe + 0.9, [D2, A2, D3, Fs3, A3], 0.12, a=0.3, r=0.9, bright=1700)
# learning from it
a = w('s9'); new, go_ = a('new'), a('found'); chord(S[10] - 0.2, new - S[10] + 0.8, [G2 - 12, D3, G3, B3, Fs4], 0.12, a=0.6, r=0.8, bright=1500); pulse_bed(S[10] + 0.4, new, [G3, B3, D4, B3], 0.06); swish(S[10] - 0.25, 1.0, 900, 300, 0.12, (0.5, 0))
for i, q in enumerate((G4, B4, D5, Fs5, A5, B5, D6)): hit(bell(q, 2.4), new - 0.05 + i * 0.09, 0.085, -0.5 + i * 0.15, 1.0)
chord(new, S[11] - new + 0.6, [E3 - 12, B2, G3, B3, D4, Fs4], 0.13, a=0.3, r=1.0, bright=2100); swish(go_, 0.8, 500, 1100, 0.08, (-0.3, 0.0)); hit(clack(420, 0.16), go_ + 0.83, 0.30, 0, 0.5); hit(thump(150, 70, 0.25), go_ + 0.83, 0.22, 0, 0.2)
# many minds: the theme, wide open
a = w('s10'); know = a('know'); rumble(S[11] - 0.2, S[12] + 0.2, 0.12, 35, 170, 0.3, 1.6, 53); x = sweep(1.6, 1400, 200, 0.6, lambda u: (1 - u) ** 1.6, 54); hit(x, S[11], 0.22, 0, 0.5)
chord(S[11] - 0.05, 3.4, [D2, A2, D3, Fs3, A3, E4], 0.15, a=0.3, r=1.0, bright=2000); chord(S[11] + 2.8, know - S[11] - 2.0, [Bb2 - 12, F2, Bb2, D3, F3, A3, C4], 0.15, a=0.5, r=0.8, bright=2100); chord(know, S[12] - know + 0.3, [D2, A2, D3, Fs3, A3, E4, A4], 0.17, a=0.4, r=2.4, bright=2300)
g7 = np.random.default_rng(22)
for i in range(34): hit(bell([D5, Fs5, A5, B5, D6, E5][i % 6], 1.5), S[11] + 0.3 + i * 0.17 + g7.uniform(0, 0.08), 0.030, g7.uniform(-0.8, 0.8), 1.0)
for q in (D3, A3, D4, A4): hit(bell(q, 3.4), know, 0.09, 0, 0.8)
hit(thump(90, 36, 1.2), know, 0.30, 0, 0.3); swish(S[11] + 0.8, 4.0, 170, 520, 0.14, (-0.3, 0.3), 6)

# ============================================================ the making of
CH = [[D2, D3, Fs3, A3, D4], [G2 - 12, D3, G3, B3, D4], [B2 - 12, D3, Fs3, B3, D4], [A2 - 12, E3, A3, Cs4, E4]]; BEAT = 0.5
def groove(t0, t1, start_=0, g=1.0, drums=True, bar=4.0):
    """A light, bouncy backing at 120 beats a minute, one chord to a bar."""
    for i in range(int(round((t1 - t0) / (BEAT / 2)))):
        t = t0 + i * BEAT / 2; ch = CH[(int((t - t0) / bar) + start_) % 4]; k = i % 16; tail = min(1, (t1 - t) / 0.8)
        if k in (0, 3, 6, 10, 12, 14): x = pan(filt(pluck(ch[[1, 3, 2, 4, 3, 2][(0, 3, 6, 10, 12, 14).index(k)]] + 12, 0.38), 200, 3600), 0.45 * (-1) ** i); add(music, x, t, 0.125 * g * tail); add(wet, x, t, 0.03 * g * tail)
        if k in (0, 6, 8, 14): add(music, pan(bass(ch[0] if ch[0] > 34 else ch[0] + 12, 0.32), 0), t, 0.19 * g * tail)
        if drums and k in (0, 8): add(music, pan(thump(120, 48, 0.28), 0), t, 0.26 * g * tail)
        if drums and k in (4, 12): add(music, pan(filt(tick(1900, 0.09, 7), 900), 0.1), t, 0.10 * g * tail)
        if drums and k % 2 == 0: add(music, pan(tick(8200, 0.025, i), 0.25), t, (0.055 if k % 4 else 0.035) * g * tail)
    for j in range(int(np.ceil((t1 - t0) / bar))): t = t0 + j * bar; chord(t, min(bar, t1 - t) + 0.5, CH[(j + start_) % 4][1:], 0.055 * g, a=0.15, r=0.6, bright=1500)
G0 = S[12] + 0.95; hit(clack(260, 0.2), G0, 0.4, 0, 0.5); hit(thump(150, 50, 0.4), G0, 0.35); swish(S[12] + 0.35, 2.6, 900, 200, 0.10, (0, 0), 7); chime(G0, (D4, Fs4, A4, D5), 0.08, 0.07)
groove(G0, w('k6')('problems') - 0.05)
# who did what
a = w('k1')
for t, q, p in ((a('claude') - 0.05, A4, 0), (a('person') - 0.05, D5, -0.5), (a('voice'), Fs5, 0.5)): hit(bell(q, 2.4), t, 0.15, p, 0.8); hit(clack(700), t, 0.12, p, 0.3)
# code in, pictures out
a = w('k2'); go_, bl, pic = a('i'), a('blender'), a('turned'); hit(filt(tone_glide(0.35, 190, 140) + tone_glide(0.35, 196, 146), None, 1500) * env(int(0.35 * SR), 0.01, 0.2), a('no') - 0.05, 0.12); swish(go_ - 0.4, 0.7, 700, 180, 0.14); g8 = np.random.default_rng(9); t = go_
while t < bl - 0.1: hit(clack(g8.uniform(1500, 2600), 0.04, int(t * 100)), t, 0.075, g8.uniform(-0.7, 0.0), 0.15); t += g8.uniform(0.05, 0.12)
hit(clack(180, 0.3), bl - 0.05, 0.4, 0, 0.4); hit(thump(100, 45, 0.5), bl - 0.05, 0.3); rumble(bl, S[14] + 0.1, 0.10, 60, 260, 0.1, 0.3, 55)
for i in range(3): hit(clack(620 + 60 * i, 0.12), bl + 0.45 + i * 0.95, 0.2, 0.2, 0.4); hit(bell([D5, Fs5, A5][i], 1.6), bl + 0.45 + i * 0.95, 0.08, 0.4, 0.7)
# parts and slices
a = w('k3')
swish(a('simple') - 0.2, 0.7, 1500, 300, 0.15, (0, 0), 11); hit(clack(300, 0.15), a('simple') - 0.12, 0.25, 0, 0.4)
for i in range(3): hit(clack(500 + 120 * i), a('simple') - 0.1 + 0.12 * i, 0.16, -0.4 + 0.4 * i, 0.3)
for cue, n_ in ((a('stretched') - 0.15, 7), (a('tubes') - 0.05, 8), (a('cones') - 0.05, 6)):
    swish(cue, 0.6, 500, 1500, 0.10, (-0.3, 0.3))
    for i in range(n_): hit(clack(g8.uniform(700, 1500), 0.07, i), cue + 0.5 + 0.3 * i / n_, 0.10, g8.uniform(-0.5, 0.5), 0.25)
s0, s1 = a('the', 1) + 0.1, a('slices') + 0.75; scale = [D4, E4, Fs4, A4, B4]
for i in range(25): t = s0 + (s1 - s0) * i / 24; hit(bell(scale[i % 5] + 12 * (i // 5) - 12, 0.7), t, 0.05, 0.3 * (-1) ** i, 0.6); hit(clack(420 + 22 * i, 0.05, i), t, 0.10, 0.3 * (-1) ** i, 0.2)
# the right spot
a = w('k4'); spot = a('spot')
for i in range(14): hit(bell([D5, A5, E5, B5, D6][i % 5], 0.5), a('all') - 0.2 + i * 0.05, 0.028, -0.7 + i * 0.1, 0.9)
swish(a('they'), spot - a('they') + 0.2, 300, 1500, 0.13, (0.5, 0), 8, 0.5); chime(spot, (D4, Fs4, A4, D5), 0.10, 0.0); hit(thump(), spot, 0.3); hit(clack(2400, 0.05), a('camera'), 0.22, 0, 0.2); hit(clack(1700, 0.05), a('camera') + 0.09, 0.2, 0, 0.2)
# every word on its cue
pent = [D4, E4, Fs4, A4, B4, D5, E5, Fs5, A5, B5]
for i, (_, u, e) in enumerate(T.W['k5']['words']): hit(bell(pent[(i * 3) % 10], 1.2), T.LINE['k5'] + u, 0.12, -0.6 + 1.2 * i / 18, 0.7)
chime(word('k5', 'cue'), (D4, A4, D5, Fs5, A5), 0.09, 0.0)
# mistakes, and mending them
a = w('k6'); pr = a('problems')
hit(filt(tone_glide(0.7, 330, 60, 0.7), None, 2200) * env(int(0.7 * SR), 0.005, 0.3), pr, 0.16, 0, 0.3); chord(pr + 0.4, a('fixed') - pr - 0.4, [D2, A2, D3, F3, Bb2 + 12], 0.075, a=0.5, r=0.4, bright=900)
for t in (a('scan'), a('letters')): x = (tone_glide(0.42, 156, 150) + tone_glide(0.42, 165, 157)) * env(int(0.42 * SR), 0.01, 0.12); hit(filt(x, None, 1300), t - 0.05, 0.13, 0, 0.3); hit(thump(80, 40, 0.4), t - 0.05, 0.25)
for i, t in enumerate(np.arange(a('so'), a('fixed') - 0.2, 0.25)): add(music, pan(filt(pluck(D3 + 2 * i, 0.3), None, 2000), 0.3 * (-1) ** i), t, 0.09)
for t, qs, p in ((a('fixed') - 0.1, (A4, D5, Fs5), -0.4), (a('tried') - 0.1, (B4, E5, G5, B5), 0.4)): swish(t, 0.6, 400, 1600, 0.13, (p, p)); chime(t + 0.42, qs, 0.11, 0.06, 2.4, p, p)
groove(a('fixed') + 0.3, S[18] + 0.35, 1, 0.8, True, 2.0)
# four notes, and then the chord they make: these are played beside the voice, not under it
a = w('k7'); each = [a('every') + i * 0.42 for i in range(4)]; ch = a('chord'); STR = (D4, Fs4, A4, D5)
for t, q, p in zip(each, STR, (-0.5, -0.2, 0.2, 0.5)): x = pan(bell(q, 2.4), p); add(solo, x, t, 0.11); add(wet, x, t, 0.08)
for q, p in zip(STR, (-0.5, -0.2, 0.2, 0.5)): x = bell(q, 4.5); x = pan(x + 0.5 * bell(q - 12, 4.5), p); add(solo, x, ch, 0.12); add(wet, x, ch, 0.12)
chord(ch, S[19] - ch + 0.5, [D2, A2, D3, Fs3, A3, D4], 0.13, a=0.05, r=1.4, bright=1900); hit(thump(100, 40, 0.8), ch, 0.25)
# every picture in the film
a = w('k8'); run, film_ = a('shown') + 0.05, a('film') - 0.05; swish(S[19] - 0.3, 2.4, 300, 1100, 0.12, (-0.4, 0.2), 9, 0.5); groove(S[19] + 0.05, a('so') - 0.1, 0, 0.75, True, 2.0)
for i in range(int(24 * (a('second') + 1.5 - run))): hit(clack(1250 if i % 2 else 1050, 0.035, i), run + i / 24, 0.085 * min(1, (a('second') + 1.5 - run - i / 24) / 0.7), 0.2 * np.sin(i * 0.2), 0.12)       # 24 clicks a second, like a projector
chord(a('so') - 0.2, film_ - a('so') + 0.5, [Bb2 - 12, F2, Bb2, D3, F3, A3, C4], 0.14, a=0.5, r=0.6, bright=1900); chord(film_, T.LENGTH - film_, [D2, A2, D3, Fs3, A3, E4, A4], 0.17, a=0.3, r=3.0, bright=2300)
for q in (D3, A3, D4, Fs4, A4): hit(bell(q, 3.8), film_, 0.09, 0, 0.8)
hit(thump(90, 36, 1.2), film_, 0.30, 0, 0.3); rumble(a('so'), T.LENGTH, 0.10, 35, 170, 0.6, 2.5, 56); swish(film_ + 0.3, 3.0, 170, 500, 0.13, (0.1, 0.6), 10)
for i in range(22): hit(bell([D5, Fs5, A5, B5, D6, E5][i % 6], 1.5), film_ + 0.2 + i * 0.16 + g7.uniform(0, 0.08), 0.030, g7.uniform(-0.8, 0.8), 1.0)
hit(bell(D6, 3.4), T.LENGTH - 2.6, 0.06, 0.2, 1.0); hit(bell(A5, 3.4), T.LENGTH - 2.25, 0.05, -0.2, 1.0)
