"""Pictures that the "making of" shows: the film's real code, and small copies of its real frames.
python tools/pictures.py code            ->  making-of/code.png, notes.png
python tools/pictures.py wall [folder]   ->  making-of/wall.jpg   (needs every frame before the last shot)"""
import glob, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
import timing as T
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(T.ROOT, 'making-of'); COLS = T.COLS
W, H = 112, 63


def lines(): return sum(1 for f in glob.glob(os.path.join(HERE, '*.py')) for l in open(f, encoding='utf-8') if l.strip())

def code(rows=40, wide=92, cols=9, px=22):
    """Pages of the film's own code, side by side."""
    font = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', px); cw = font.getlength('0'); lh = int(px * 1.24); page = int(cw * wide + 60); im = Image.new('RGB', (page * cols, lh * rows), (3, 5, 11)); d = ImageDraw.Draw(im)
    src = []
    for f in ('kit', 'scenes', 'why', 'making'): src += [l.rstrip('\n') for l in open(os.path.join(HERE, f + '.py'), encoding='utf-8') if l.strip()][8:8 + rows * 3]
    pat = re.compile(r"(#.*)|('[^']*'|\"[^\"]*\")|\b(def|for|in|return|if|else|import|from|class|lambda|and|or|not|while)\b|(\b\d+\.?\d*\b)")
    for i, l in enumerate(src[:rows * cols]):
        x0, y = (i // rows) * page + 30, (i % rows) * lh; l = l[:wide]; d.text((x0, y), l, font=font, fill=(150, 176, 206))
        for m in pat.finditer(l):
            c = [(96, 150, 110), (255, 170, 88), (92, 190, 255), (255, 120, 104)][next(k for k in range(4) if m.group(k + 1))]; x = x0 + m.start() * cw; d.rectangle((x, y, x + cw * len(m.group()), y + lh - 1), fill=(3, 5, 11)); d.text((x, y), m.group(), font=font, fill=c)
    im.save(os.path.join(OUT, 'code.png')); print('code.png', im.size, lines(), 'lines of code in all')

def notes():
    """The real lines of sound.py that give every idea its note."""
    src = [l.rstrip('\n') for l in open(os.path.join(HERE, 'sound.py'), encoding='utf-8')]; i = next(k for k, l in enumerate(src) if l.startswith('def bell')); j = next(k for k, l in enumerate(src) if 'NOTE = dict(' in l); q = src[j][src[j].index('NOTE = dict('):]
    show = src[i:i + 4] + [''] + [q[:q.index('austin')], '            ' + q[q.index('austin'):]] + src[j + 1:j + 2]; px = 30; font = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', px); im = Image.new('RGB', (1900, len(show) * 46 + 20), (3, 5, 11)); d = ImageDraw.Draw(im)
    for k, l in enumerate(show): d.text((20, 10 + k * 46), l[:112], font=font, fill=(255, 176, 96) if 'NOTE' in l or 'austin=' in l else (140, 180, 220))
    im.save(os.path.join(OUT, 'notes.png')); print('notes.png', im.size)

def wall(folder):
    n = T.frames(19)[0]; im = Image.new('RGB', (COLS * W, -(-n // COLS) * H))
    def one(i): return i, Image.open(os.path.join(folder, 'f%04d.png' % i)).convert('RGB').resize((W, H), Image.BOX, reducing_gap=2)
    with ThreadPoolExecutor(6) as ex:
        for i, t in ex.map(one, range(n)): im.paste(t, (i % COLS * W, i // COLS * H))
    im.save(os.path.join(OUT, 'wall.jpg'), quality=93); print('wall.jpg', im.size, n, 'pictures')


if __name__ == '__main__': wall(sys.argv[2] if len(sys.argv) > 2 else os.path.join(T.ROOT, 'frames')) if sys.argv[1] == 'wall' else (code(), notes())
