"""The address of Look inside on the last screen of both films, which stands a few seconds longer.
python tools/ask.py look             the two new endings, as out/ask/look.jpg
python tools/ask.py make             out/inside-the-mind-extended.mp4 and out/inside-the-mind.mp4 again; the ones before are kept in out/before-ask/
python tools/ask.py web              the smaller copies for the web page (tools/web.sh calls it)
The flight slows down until it stands still; the pictures come from frames/ and frames-one-minute-ending/."""
import os, re, shutil, struct, subprocess, sys, wave
import numpy as np, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont, PngImagePlugin
FF = imageio_ffmpeg.get_ffmpeg_exe(); R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/'); W, H, F = 1920, 1080, np.float32; O = R + '/out/ask'; OLD = R + '/out/before-ask'
SITE = 'toontalk.github.io/inside-the-mind/look-inside'; ASK = 'Questions? Ask them at  '
# film, how many pictures it had, how many more, from which picture on the ending is new, where that picture is, height of the new line, sound, captions, copy for the web
FILMS = dict(long=('inside-the-mind-extended', 4647, 120, 4570, 'frames', 963, 'mix.wav', 'inside-the-mind-extended.srt', 'inside-the-mind.mp4'), short=('inside-the-mind', 1440, 96, 1366, 'frames-one-minute-ending', 941, 'mix-one-minute.wav', 'inside-the-mind-one-minute.srt', 'inside-the-mind-one-minute.mp4'))
sm = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(float(np.clip((x - a) / (b - a), 0, 1)))
def run(*a): r = subprocess.run([FF, '-hide_banner', '-loglevel', 'warning', '-y', *a], capture_output=True, text=True, encoding='utf-8'); print(r.stderr[-900:], end=''); assert r.returncode == 0
def count(p): return int(re.findall(r'frame= *(\d+)', subprocess.run([FF, '-hide_banner', '-i', p, '-map', '0:v', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
def marks(p):
    """What a picture says about its colors, to say the same in the new ones."""
    b = open(p, 'rb').read(); i = 8; q = PngImagePlugin.PngInfo()
    while i < len(b):
        n, c = struct.unpack('>I4s', b[i:i + 8])
        if c in (b'sRGB', b'gAMA', b'cHRM', b'cICP'): q.add(c, b[i + 8:i + 8 + n])
        if c == b'IDAT': return q
        i += 12 + n
def words(y):
    ft = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', 34); ft.set_variation_by_axes([500, 100]); a, b = ft.getlength(ASK), ft.getlength(SITE); x = (W - a - b) / 2; out = []
    for s, at, c in ((ASK, x, (0.72, 0.86, 1.0)), (SITE, x + a, (1.0, 0.80, 0.45))):
        I = Image.new('L', (W, H), 0); ImageDraw.Draw(I).text((at, y), s, fill=255, font=ft, anchor='lm'); g = lambda r: np.asarray(I.filter(ImageFilter.GaussianBlur(r)), F)[..., None] / 255; out.append((np.asarray(I, F)[..., None] / 255, np.clip(1.3 * g(5) + 1.5 * g(14), 0, 1), np.array(c, F)))
    return out
def ending(k, only=None):
    """[(number, picture)] from the first new one on"""
    name, n, more, first, d, y, *_ = FILMS[k]; pic = lambda i: np.asarray(Image.open('%s/%s/f%04d.png' % (R, d, i)).convert('RGB'), F) / 255; a, z = n - 72, n - 1; L = z - a; D = n + more - a - 27; T = words(y); keep = {}
    for i in range(first, n + more):
        if only and i not in only: continue
        s = i if i < a else a + L * (1 - (1 - min(1, (i - a) / D)) ** (D / L)); q = min(z, int(s)); u = s - q
        for j in (q, min(z, q + 1)):
            if j not in keep: keep = {v: w for v, w in keep.items() if v >= q}; keep[j] = pic(j)
        p = keep[q] + (keep[min(z, q + 1)] - keep[q]) * u; v = sm(a + 6, a + 24, i)
        for m, g, c in T: p = p * (1 - 0.55 * g * v); p = p + (c - p) * m * v + 0.10 * g * c * v
        yield i, (np.clip(p, 0, 1) * 255 + 0.5).astype(np.uint8)
def draw(k):
    d = O + '/' + k; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); m = marks('%s/%s/f%04d.png' % (R, FILMS[k][4], FILMS[k][3]))
    for i, x in ending(k): Image.fromarray(x).save('%s/f%04d.png' % (d, i), pnginfo=m, compress_level=2)
def pictures(k, noise):
    """The film's pictures: the old ones up to the new ending, then the new ones; the film opens from black and closes to black."""
    _, n, more, first, *_ = FILMS[k]; T = (n + more) / 24
    return ['-framerate', '24', '-i', R + '/frames/f%04d.png', '-framerate', '24', '-start_number', str(first), '-i', O + '/' + k + '/f%04d.png'], '[0:v]trim=end_frame=%d,setpts=PTS-STARTPTS,setsar=1[a];[1:v]setpts=PTS-STARTPTS,setsar=1[b];[a][b]concat=n=2:v=1:a=0,vignette=angle=0.42,noise=alls=%d:allf=t,fade=t=in:st=0:d=0.9,fade=t=out:st=%.2f:d=1.1,format=yuv420p[v]' % (first, noise, T - 1.1), T
def pcm(p, *f): return np.frombuffer(subprocess.run([FF, '-loglevel', 'error', '-i', p, *f, '-ar', '48000', '-ac', '2', '-f', 'f32le', '-'], capture_output=True).stdout, '<f4').reshape(-1, 2)
def sound(k, base):
    """The film's own sound, as loud as before, and a quiet last chord from where it dies away."""
    name, n, more, *_ = FILMS[k]; raw, was = pcm(R + '/audio/' + FILMS[k][6]), pcm(base); m = min(len(raw), len(was)); u = 20 * np.log10(np.sqrt((was[:m] ** 2).mean() / (raw[:m] ** 2).mean())); a = pcm(R + '/audio/' + FILMS[k][6], '-af', 'volume=%.2fdB,alimiter=limit=0.87:level=false' % u); m = n * 2000; z = np.zeros(((n + more) * 2000, 2)); a = a[:m]; z[:len(a)] = a
    s = m - 48000 * 5 // 2; d = (len(z) - s) / 48000; t = np.arange(len(z) - s) / 48000; g = np.random.default_rng(3); x = np.zeros((len(t), 2)); env = np.clip(t / 1.4, 0, 1) * np.clip((d - 0.1 - t) / 2.6, 0, 1) ** 1.3
    for i, q in enumerate((50, 57, 62, 66, 69, 76)):          # D, as the film itself ends
        f = 440 * 2 ** ((q - 69) / 12)
        for c, dt in ((0, 0.9985), (1, 1.0015)): x[:, c] += env * sum(np.sin(2 * np.pi * f * dt * h * t + g.uniform(0, 6)) / h ** 2.1 for h in range(1, 7)) * 0.16
        v = np.clip(t - 1.3 - 0.28 * i, 0, None); b = np.minimum(1, v / 0.004) * (np.sin(4 * np.pi * f * v) * np.exp(-2.1 * v) + 0.35 * np.sin(8 * np.pi * f * v) * np.exp(-4 * v)) * 0.17; p = 0.5 + 0.3 * (-1) ** i; x += np.stack([b * (1 - p), b * p], 1) * 1.6
    x *= np.clip((d - t) / 0.3, 0, 1)[:, None]; x *= 10 ** (-26 / 20) / np.sqrt((x[2 * 48000:4 * 48000] ** 2).mean()); z[s:] += x; print('sound %+.1f dB, loudest %.2f' % (u, abs(z).max())); p = O + '/%s.wav' % k
    with wave.open(p, 'wb') as h: h.setnchannels(2); h.setsampwidth(2); h.setframerate(48000); h.writeframes((np.clip(z, -0.98, 0.98) * 32767).astype('<i2').tobytes())
    return p
def make(k):
    name, n, more, _, _, _, _, srt, _ = FILMS[k]; full = R + '/out/%s.mp4' % name; base = OLD + '/%s.mp4' % name; os.makedirs(OLD, exist_ok=True)
    if not os.path.exists(base): shutil.copy2(full, base)
    assert count(base) == n, count(base); draw(k); wav = sound(k, base); meta = O + '/%s.txt' % k; run('-i', base, '-f', 'ffmetadata', meta); m = open(meta, encoding='utf-8').read(); m = re.sub(r'(?m)^(encoder|major_brand|minor_version|compatible_brands)=.*\n', '', m); m = re.sub(r'(?m)^comment=', 'comment=Questions about the film: https://%s/ ' % SITE, m, count=1)
    if 'END=' in m: i = m.rindex('END='); tb = re.findall(r'TIMEBASE=1/(\d+)', m)[-1]; m = m[:i] + re.sub(r'^END=\d+', 'END=%d' % round((n + more) / 24 * int(tb)), m[i:])
    open(meta, 'w', encoding='utf-8').write(m); I, G, T = pictures(k, 2); new = O + '/%s.mp4' % k
    run(*I, '-i', wav, '-i', R + '/out/' + srt, '-i', meta, '-filter_complex', G, '-map', '[v]', '-map', '2:a', '-map', '3:s', '-map_metadata', '4', '-map_chapters', '4', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-tune', 'film', '-threads', '4', '-c:a', 'aac', '-b:a', '224k', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-disposition:s:0', '0', '-movflags', '+faststart', '-t', '%.3f' % T, new)
    assert count(new) == n + more, count(new); os.replace(new, full); print('DONE %s: %d + %d pictures, %d:%05.2f' % (name, n, more, T // 60, T % 60))
def web(k):
    if not os.path.isdir(O + '/' + k): draw(k)
    name, n, more, *_, to = FILMS[k]; full = R + '/out/%s.mp4' % name; I, G, T = pictures(k, 1); new = O + '/web-%s.mp4' % k
    run(*I, '-i', full, '-filter_complex', G, '-map', '[v]', '-map', '2:a', '-map', '2:s', '-map_metadata', '2', '-map_chapters', '2', '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-tune', 'film', '-threads', '4', '-c:a', 'copy', '-c:s', 'copy', '-movflags', '+faststart', '-t', '%.3f' % T, new); assert count(new) == n + more; os.replace(new, R + '/film/' + to); print('DONE film/%s %.1f MB' % (to, os.path.getsize(R + '/film/' + to) / 1e6))
if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); some = sys.argv[2:] or list(FILMS)
    if sys.argv[1] == 'look':
        im = Image.new('RGB', (1920, 1080))
        for r, k in enumerate(some):
            n, more = FILMS[k][1:3]
            for c, (i, x) in enumerate(ending(k, (n - 60, n + more - 30))): im.paste(Image.fromarray(x).resize((960, 540), Image.LANCZOS), (c * 960, r * 540))
        im.save(O + '/look.jpg', quality=92)
    else: [dict(make=make, web=web)[sys.argv[1]](k) for k in some]
