"""When everything happens, in seconds from the start of the film. Shared by the pictures and the sound."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 24
COLS = 72         # small pictures in each row of making-of/wall.jpg
W = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8'))
# the film
LINE = dict(s1=1.6, s2=9.75, s3=15.45, s4a=26.75, m1=36.45, s4b=37.75, s5=40.55, m2=48.35, s6=51.25)
SHOT = {1: (0.0, 9.5), 2: (9.5, 15.25), 3: (15.25, 26.5), 4: (26.5, 40.25), 5: (40.25, 50.75), 6: (50.75, 58.0)}


def follow(shot, lead, *lines, tail=0.4, gap=0.35):
    """Add a shot after the last one: a pause, its lines with gaps between them, and a tail."""
    a = t = max(e for _, e in SHOT.values()); t += lead
    for i in lines: LINE[i] = round(t, 3); t += W[i]['length'] + gap
    SHOT[shot] = (a, round((t - gap + tail) * FPS) / FPS)

# why look inside
follow(7, 0.6, 's7a', 's7b', 's7d', 'm3', tail=0.6); follow(8, 0.4, 's7c', tail=0.7); follow(9, 0.35, 's8', tail=0.7); follow(10, 0.4, 's9', tail=0.7); follow(11, 0.6, 's10', tail=3.6)
# the making of
MAKING = SHOT[11][1]
follow(12, 2.0, 'k1', tail=0.4); follow(13, 0.3, 'k2', tail=0.5); follow(14, 0.35, 'k3', tail=0.6); follow(15, 0.4, 'k4', tail=0.8); follow(16, 0.5, 'k5', tail=0.5)
follow(17, 0.35, 'k6', tail=0.7); follow(18, 0.35, 'k7', tail=2.6); follow(19, 0.4, 'k8', tail=4.4)
LENGTH = SHOT[19][1]


def word(line, w, nth=0):
    """Start time of the nth use of a word in a line."""
    hits = [a for x, a, b in W[line]['words'] if x.lower().strip('.,!?') == w.lower()]
    return LINE[line] + hits[nth]


def frames(shot):
    a, b = SHOT[shot]
    return round(a * FPS), round(b * FPS) - 1


if __name__ == '__main__':
    for k, (a, b) in SHOT.items(): print('shot %2d  %7.2f to %7.2f  frames %d-%d' % (k, a, b, *frames(k)))
    print('length %.2f s, %d frames' % (LENGTH, round(LENGTH * FPS)))
