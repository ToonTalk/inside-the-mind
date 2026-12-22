"""Makes the soundtrack: narration, an original synthesized score, and effects, all placed by tools/timing.py.
python tools/sound.py  ->  audio/mix.wav, out/inside-the-mind-extended.srt"""
import json, os, re, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timing as T
SR = 48000; N = int(T.LENGTH * SR); rng = np.random.default_rng(4); word = T.word
hz = lambda n: 440 * 2 ** ((n - 69) / 12)            # MIDI note number to pitch
D2, F2, G2, A2, Bb2, C3, D3, F3, Fs3, G3, A3, B3, C4, D4, E4, F4, Fs4, G4, A4, B4, D5, E5, Fs5, G5, A5, B5, D6 = 38, 41, 43, 45, 46, 48, 50, 53, 54, 55, 57, 59, 60, 62, 64, 65, 66, 67, 69, 71, 74, 76, 78, 79, 81, 83, 86


def filt(x, lo=None, hi=None, order=2):
    if lo: x = sosfilt(butter(order, lo, 'high', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(order, hi, 'low', fs=SR, output='sos'), x, axis=0)
    return x
def env(n, a, r, curve=1.0):
    e = np.ones(n); a, r = min(n, int(a * SR)), min(n, int(r * SR))
    if a: e[:a] *= np.linspace(0, 1, a) ** curve
    if r: e[-r:] *= np.linspace(1, 0, r) ** curve
    return e
def pan(x, p):
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
def add(bus, x, t, g=1.0):
    if x.ndim == 1: x = np.stack([x, x], 1)
    i = int(t * SR); j = max(0, -i); i = max(0, i); n = min(len(x) - j, N - i)
    if n > 0: bus[i:i + n] += g * x[j:j + n]
def hall(sec, dark=4500, seed=1):
    n = int(sec * SR); g = np.random.default_rng(seed); x = g.normal(size=(n, 2)) * np.exp(-6.2 * np.arange(n) / n)[:, None]
    x = filt(x, 180, dark); x[: int(0.012 * SR)] *= 0.2; return x / np.sqrt((x ** 2).sum(0))
def reverb(x, ir): return np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x)] for k in (0, 1)], 1)
def saw(f, n, phase=0.0):
    """A soft-edged saw made of its first harmonics, so it never aliases."""
    t = np.arange(n) / SR; out = np.zeros(n)
    for k in range(1, min(14, int(9000 / f)) + 1): out += np.sin(2 * np.pi * (k * f * t + k * phase)) / k ** 1.25
    return out * 0.5

def pad(notes, dur, a=1.5, r=2.0, bright=1400):
    n = int(dur * SR); out = np.zeros((n, 2))
    for q in notes:
        for d, p in ((-0.07, -0.7), (0.0, 0.1), (0.06, 0.7)): out += pan(saw(hz(q + d), n, rng.random()), p + rng.uniform(-0.15, 0.15))
    out = filt(out, 70, bright); t = np.arange(n) / SR; out *= (1 + 0.12 * np.sin(2 * np.pi * 0.21 * t))[:, None]
    return out * env(n, a, r, 1.4)[:, None] / len(notes) ** 0.7
def bell(q, dur=2.8, g=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(q)
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in ((1, 1, 1.7), (2.0, 0.35, 3.0), (3.01, 0.22, 4.5), (5.4, 0.10, 8)))
    return x * env(n, 0.003, 0.1) * g * 0.5
def pluck(q, dur=0.32):
    n = int(dur * SR); t = np.arange(n) / SR; return saw(hz(q), n) * np.exp(-t * 13) * env(n, 0.002, 0.03)
def bass(q, dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(q); return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)) * env(n, 0.02, min(0.4, dur / 2))
def thump(f0=95, f1=38, dur=0.9):
    n = int(dur * SR); t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t * 18); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2)
def sweep(dur, f0, f1, width=0.5, shape=None, seed=0):
    """Wind-like noise whose pitch glides from f0 to f1."""
    n = int(dur * SR); x = np.random.default_rng(seed).normal(size=n); out = np.zeros(n); bands = np.geomspace(min(f0, f1) * 0.8, max(f0, f1) * 1.25, 14)
    c = np.log(np.geomspace(f0, f1, n))
    for b in bands: out += filt(x, b * 0.86, b * 1.16) * np.exp(-((c - np.log(b)) / width) ** 2)
    e = shape(np.linspace(0, 1, n)) if shape else np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return out * e / (np.abs(out).max() + 1e-9)
def tone_glide(dur, f0, f1, p=1.0):
    n = int(dur * SR); u = np.linspace(0, 1, n) ** p; f = f0 * (f1 / f0) ** u; ph = 2 * np.pi * np.cumsum(f) / SR; return np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)

music = np.zeros((N, 2)); fx = np.zeros((N, 2)); wet = np.zeros((N, 2)); voice = np.zeros((N, 2)); vwet = np.zeros((N, 2)); clean = np.zeros(N); solo = np.zeros((N, 2))
def hit(x, t, g=1.0, p=0.0, w=0.5, bus=None):
    s = pan(x, p) if x.ndim == 1 else x; add(fx if bus is None else bus, s, t, g); add(wet, s, t, g * w)

# ---------------------------------------------------------------- the score
def chord(t, dur, notes, g=0.15, **k): x = pad(notes, dur, **k); add(music, x, t, g); add(wet, x, t, g * 0.5)
chord(0.0, 10.4, [D2, A2, D3, F3, A3, E4], a=2.8, r=1.6, bright=1100)
chord(5.0, 5.2, [Bb2, F3, A3, D4], 0.10, a=1.6, r=1.0, bright=1500)
for t, q in ((0.7, A4), (1.0, D5), (4.6, E5), (8.95, D5), (9.15, A5)): hit(bell(q), t, 0.09, rng.uniform(-0.5, 0.5), 0.9)
# the flight: a running pulse, which lets go when the ship slows down to look at one number
slow = word('s2', 'one'); beat = 0.125
for i in range(int((slow - 9.5) / beat)):
    t = 9.5 + i * beat; q = [D3, A3, D4, F4, A4, F4, D4, A3][i % 8] + (0 if (i // 8) % 2 == 0 else -2); x = pan(filt(pluck(q), None, 2600), 0.5 * np.sin(i * 0.8)); add(music, x, t, 0.17); add(wet, x, t, 0.07)
    if i % 4 == 0: add(music, pan(thump(80, 42, 0.35), 0), t, 0.26)
chord(9.4, 3.8, [D2, A2, D3, F3], 0.15, a=0.2, r=1.2, bright=1700)
chord(12.2, 4.2, [D2, A2, E4, A4], 0.10, a=0.8, r=1.2, bright=1200)
for t, q in ((12.75, E5), (13.35, F4 + 12), (14.35, G4 + 13)): hit(bell(q, 3.0), t, 0.08, 0.3, 1.0)
# the search, and the pattern snapping into place
snap = word('s3', 'into') - 0.1; tex = word('s3', 'texas')
chord(15.2, snap - 15.2 + 0.25, [D3, A3, C4, E4], 0.11, a=1.2, r=0.3, bright=1700)
n = int((snap - 16.0) * SR); r = tone_glide(snap - 16.0, 110, 440, 1.6) * np.linspace(0, 1, n) ** 2.2; add(music, filt(r, 100, 2500), 16.0, 0.045)
for i in range(46):         # the dots, ticking faster as they line up
    u = (i / 46) ** 0.62; t = 16.6 + (snap - 16.6) * u; hit(bell([D5, E5, A5, B5, D6][i % 5], 0.35), t, 0.018 + 0.03 * u, rng.uniform(-0.8, 0.8), 0.8)
for q in (D3, A3, D4, Fs4, A4): hit(bell(q, 3.2), snap + 0.02, 0.075, rng.uniform(-0.4, 0.4), 0.9)
hit(thump(), snap, 0.35, 0, 0.3)
chord(snap, 26.9 - snap, [D2, A2, D3, Fs3, A3, E4], 0.13, a=0.25, r=1.4, bright=1900); chord(tex - 0.05, 4.4, [G2, D3, G3, B3, Fs4], 0.10, a=0.3, r=1.6, bright=1700)
for q, d in ((A4, 0), (D5, 0.05), (Fs5, 0.10)): hit(bell(q, 3.4), tex + d, 0.12, 0.25, 1.0)
hit(bell(A5, 2.6), word('s3', 'feature'), 0.07, 0.4, 1.0)
# the circuit: every idea has a note, and the finished circuit is a chord
def pulse_bed(t0, t1, notes, g=0.10):
    for i in range(int((t1 - t0) / 0.25)):
        t = t0 + i * 0.25; x = pan(filt(pluck(notes[i % len(notes)], 0.4), None, 1500), 0.45 * (-1) ** i); add(music, x, t, g); add(wet, x, t, g * 0.35)
    for t in np.arange(t0, t1 - 0.2, 1.0): add(music, pan(bass(D2 - 12 + (0 if int(t - t0) % 4 < 2 else 5), 0.8), 0), t, 0.17)
dal, tx, cap, ans = word('s4a', 'dallas', 1), word('s4a', 'texas'), word('s4a', 'capital', 1), T.LINE['m1']; NOTE = dict(dallas=D4, texas=Fs4, capital=A4, austin=D5, california=G4, sacramento=B4 + 3)
def light(t, q, p, g=0.17): hit(bell(q, 3.0), t, g, p, 0.9); hit(bell(q - 12, 2.2), t, g * 0.7, p, 0.6); hit(thump(120, 55, 0.4), t, 0.16, p, 0.2)
def zap(t0, t1, p0, p1, q=D4):
    d = t1 - t0; x = tone_glide(d, hz(q), hz(q + 12)) * 0.25 + sweep(d, 900, 3600, 0.35, lambda u: u ** 0.7 * (1 - u) ** 0.15, 5); x *= env(len(x), 0.05, 0.05); u = np.linspace(0, 1, len(x)); hit(pan(x, p0 + (p1 - p0) * u), t0, 0.10, 0, 0.5)
chord(26.4, 5.6, [D2, A2, D3, E4], 0.10, a=0.5, r=1.2, bright=1300); pulse_bed(26.5, 31.25, [D3, A3, D4, A3, E4, A3, D4, A3], 0.085)
for i, w in enumerate((('what\'s', 0), ('capital', 0), ('of', 0), ('that', 0), ('dallas', 0), ('is', 0))): hit(filt(sweep(0.09, 2500, 1800, 0.4, lambda u: (1 - u) ** 3, i), 900), word('s4a', w[0], w[1]) - 0.1, 0.10, -0.3 + 0.12 * i, 0.4)
light(dal, NOTE['dallas'], -0.5); zap(dal + 0.12, tx, -0.5, 0.0); light(tx, NOTE['texas'], 0.0); light(cap, NOTE['capital'], 0.1); zap(ans - 0.85, ans, 0.0, 0.5, Fs4); light(ans, NOTE['austin'], 0.4, 0.2)
pulse_bed(32.0, 36.2, [D3, A3, D4, Fs4, A3, D4], 0.08); chord(31.8, 4.9, [D2, A2, D3, A3], 0.10, a=0.8, r=0.8, bright=1500); chord(36.4, 4.2, [D2, A2, D3, Fs3, A3, E4], 0.14, a=0.15, r=1.4, bright=2100)
for i, q in enumerate((D4, Fs4, A4, D5)): hit(bell(q, 2.6), word('s4b', 'circuit') - 0.25 + i * 0.12, 0.11, -0.5 + i * 0.33, 0.9)
# the test
out_, put_, land, back, say = word('s5', 'take'), word('s5', 'put'), word('s5', 'california') + 0.35, word('s5', 'now') + 0.35, T.LINE['m2']
chord(40.2, 4.2, [D2, A2, C3 + 12, F3], 0.12, a=0.5, r=0.5, bright=1200)
for i, t in enumerate(np.arange(40.6, out_ - 0.1, 0.5)): add(music, pan(bass(D2 - 12, 0.32), 0), t, 0.21); add(music, pan(filt(pluck([D3, F3, A3, F3][i % 4], 0.5), None, 1200), 0.3 * (-1) ** i), t + 0.25, 0.09)
n = int(0.95 * SR); hit(filt(tone_glide(0.95, 420, 48, 0.8), None, 1800) * np.linspace(1, 0, n) ** 0.8, out_ + 0.2, 0.17, 0, 0.6)        # the power draining away
hum = tone_glide(land - out_ + 0.5, 118, 176) * env(int((land - out_ + 0.5) * SR), 0.25, 0.4); hit(filt(hum * (1 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(len(hum)) / SR)), None, 900), out_ - 0.3, 0.075, 0, 0.5)
light(land, NOTE['california'], -0.1, 0.19); zap(back, say - 0.1, -0.1, 0.5, G4); chord(land - 0.1, say - land + 0.4, [G2 - 12, D3, G3, B3], 0.10, a=0.5, r=0.4, bright=1500)
for i, t in enumerate(np.arange(land + 0.1, say - 0.3, 0.125)): add(music, pan(filt(pluck([G3, B3, D4, G4][i % 4]), None, 1900), 0.4 * (-1) ** i), t, 0.05 + 0.006 * i)
for d, g in ((-0.55, 0.10), (-0.30, 0.13), (-0.02, 0.24)): hit(filt(sweep(0.07, 1600, 500, 0.5, lambda u: (1 - u) ** 4, 9), 200), say + d, g, 0.45, 0.4)       # the board turning over
for i, q in enumerate((G3, B3, D4, G4, B4)): hit(bell(q, 3.2), say + 0.01 * i, 0.11, 0.3, 0.9)
hit(thump(110, 45, 0.8), say, 0.28, 0.2, 0.3); chord(say, 3.2, [G2 - 12, G2, D3, G3, B3, Fs4], 0.14, a=0.12, r=1.2, bright=2200)
# out into space again
mech, intp = word('s6', 'mechanistic'), word('s6', 'interpretability')
chord(50.7, 3.4, [D2, A2, D3, Fs3, A3, E4], 0.15, a=0.4, r=1.0, bright=2000); chord(53.6, 3.2, [Bb2 - 12, F2, Bb2, D3, F3, A3, C4], 0.15, a=0.5, r=1.0, bright=2100); chord(56.3, 3.7, [D2, A2, D3, Fs3, A3, E4, A4], 0.17, a=0.5, r=2.6, bright=2300)
g6 = np.random.default_rng(21)
for i in range(30): hit(bell([D5, Fs5, A5, B5, D6, E5][i % 6], 1.5), 51.0 + i * 0.165 + g6.uniform(0, 0.08), 0.030, g6.uniform(-0.8, 0.8), 1.0)
for q in (D3, A3, D4): hit(bell(q, 3.0), mech, 0.09, 0, 0.8); hit(bell(q + 7, 3.0), intp, 0.08, 0, 0.8)
hit(thump(90, 36, 1.2), mech, 0.30, 0, 0.3); hit(bell(D6, 3.4), 57.4, 0.06, 0.2, 1.0); hit(bell(A5, 3.4), 57.75, 0.05, -0.2, 1.0)

# ---------------------------------------------------------------- effects
def rumble(t0, t1, g, lo=35, hi=170, a=0.6, r=0.6, seed=3):
    n = int((t1 - t0) * SR); x = filt(np.random.default_rng(seed).normal(size=(n, 2)), lo, hi); add(fx, x / np.abs(x).max() * env(n, a, r)[:, None], t0, g)
u_ = lambda peak, k: (lambda u: np.exp(-((u - peak) / k) ** 2) * (1 - u) ** 0.3)
x = sweep(4.2, 900, 170, 0.55, u_(0.26, 0.17), 11); hit(pan(x, np.linspace(-1.0, 0.0, len(x))), 0.45, 0.42, 0, 0.35)                       # the ship passing
rumble(0, 9.6, 0.10, a=2.0); x = sweep(2.0, 180, 1500, 0.6, lambda u: u ** 2.4 * (1 - u) ** 0.12, 12); hit(x, 7.6, 0.26, 0, 0.4)              # and diving in
rumble(9.5, 15.4, 0.16, 40, 240, 0.1, 0.8, 7)
for i in range(4): x = sweep(0.55, 700, 260, 0.5, None, 20 + i); hit(pan(x, np.linspace(-0.7, 0.7, len(x)) * (-1) ** i), 9.65 + i * 0.70, 0.15, 0, 0.3)
x = sweep(1.5, 900, 140, 0.5, lambda u: (1 - u) ** 1.2 * np.minimum(1, u * 8), 30); hit(x, slow - 0.05, 0.20, 0, 0.3)
rumble(15.2, 26.6, 0.09, 35, 150, 0.4, 0.8, 8); x = sweep(3.0, 300, 2600, 0.5, lambda u: u * (1 - u) ** 1.4 * 3, 31); hit(x, 15.6, 0.11, 0, 0.8)      # the scan
rumble(26.4, 50.9, 0.07, 35, 140, 0.4, 0.4, 9)
x = sweep(1.5, 220, 700, 0.5, None, 32); hit(pan(x, np.linspace(-0.9, -0.3, len(x))), 26.4, 0.17, 0, 0.3)
for t, d, f0, f1, g, p in ((31.3, 1.0, 300, 900, .15, (-.2, -.5)), (tx - 0.1, 0.8, 300, 800, .10, (-.6, 0)), (38.0, 1.4, 700, 250, .13, (.4, 0)), (40.1, 0.7, 250, 900, .16, (0, 0)), (46.9, 1.2, 300, 1000, .14, (-.1, .5))):
    x = sweep(d, f0, f1, 0.5, None, int(t * 10)); hit(pan(x, np.linspace(*p, len(x))), t, g, 0, 0.3)
rumble(50.7, 59, 0.12, 35, 170, 0.2, 1.5, 10); x = sweep(1.6, 1500, 200, 0.6, lambda u: (1 - u) ** 1.6, 40); hit(x, 50.72, 0.26, 0, 0.5)
x = sweep(4.4, 160, 520, 0.5, u_(0.72, 0.28), 41); hit(pan(x, np.linspace(0.1, 0.7, len(x))), 51.9, 0.17, 0, 0.3)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'score2.py'), encoding='utf-8').read())       # why look inside, and the making of

# ---------------------------------------------------------------- the voices
def load(i):
    with wave.open(os.path.join(T.ROOT, 'audio', i + '.wav')) as w: x = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768; sr = w.getframerate()
    return resample_poly(x, SR // np.gcd(SR, sr), sr // np.gcd(SR, sr))
def level(x, db): a = np.sort(np.abs(x))[int(len(x) * 0.6):]; return x * 10 ** (db / 20) / np.sqrt((a ** 2).mean())
for i, t in T.LINE.items():
    x = load(i); end = t + len(x) / SR
    if i[0] in 'sk':
        x = level(filt(x, 85), -16); x = np.tanh(x * 1.15) / 1.15; add(voice, x, t); add(vwet, x, t, 0.05)
    else:                                                       # the mind itself: the same word, doubled deep and wide in a huge space
        k = 0.94; idx = np.arange(0, len(x) - 1, k); slow_ = np.interp(np.arange(0, len(x) - 1, 0.79), np.arange(len(x)), x); m = np.interp(idx, np.arange(len(x)), x); x = level(m, -15); lowr = filt(level(slow_, -19), 60, 1500)
        add(voice, pan(x, 0), t); add(voice, pan(x, -0.7), t + 0.017, 0.35); add(voice, pan(x, 0.7), t + 0.026, 0.35); add(voice, pan(lowr, 0), t, 0.7); add(vwet, x, t, 0.55)
    add_ = np.zeros((N, 2)); add(add_, np.ones(int((end - t + 0.12) * SR)), t - 0.08); clean = np.maximum(clean, add_[:, 0])
k = int(0.16 * SR); duck = fftconvolve(clean, np.hanning(k) / np.hanning(k).sum(), 'same'); big, room = hall(3.4), hall(4.2, 3200, 2)
bed = music * 1.0 + fx + reverb(wet, big) * 0.9; bed *= (1 - 0.75 * duck)[:, None]
mix = bed * 0.95 + solo + voice + reverb(vwet, room) * 0.9; tt = np.arange(N) / SR; mix *= (np.minimum(1, tt / 0.4) * np.clip((T.LENGTH - tt) / 1.3, 0, 1) ** 1.2)[:, None]
pk = np.abs(mix).max(); mix = np.tanh(mix * 0.95 / max(1, pk) * 1.1) if pk > 1 else mix
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); on = clean > 0.5
print('peak %.2f | under the voice: voice %.1f dB, everything else %.1f dB | between lines %.1f dB' % (pk, db(voice[on]), db(bed[on]), db(bed[~on])))
with wave.open(os.path.join(T.ROOT, 'audio', 'mix.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32700).astype('<i2').tobytes())

# ---------------------------------------------------------------- captions
SC = json.load(open(os.path.join(T.ROOT, 'script.json'), encoding='utf-8')); caps = []
for l in SC['lines']:
    ws, W, i = l['text'].split(), T.W[l['id']], 0; wd = W['words']; at = lambda j: wd[min(round(j * len(wd) / len(ws)), len(wd) - 1)][1]        # the transcriber sometimes splits or joins a number or a hyphenated word
    for part in re.findall(r'.+?[.!?:]+(?=\s|$)', l['text']):
        n = len(part.split()); a = T.LINE[l['id']] + at(i); i += n; b = T.LINE[l['id']] + (at(i) if i < len(ws) else W['length'] + 0.3); caps.append([a, b, ('AI: ' if l['who'] == 'mind' else 'Claude: ' if l['id'] == 'k1' and i == n else '') + part.strip()])
st = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
open(os.path.join(T.ROOT, 'out', 'inside-the-mind-extended.srt'), 'w', encoding='utf-8').write('\n'.join('%d\n%s --> %s\n%s\n' % (i + 1, st(a), st(b), s) for i, (a, b, s) in enumerate(caps)))
print(len(caps), 'captions; last:', caps[-1])
