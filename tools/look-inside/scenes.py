"""The scenes that the page "Look inside" shows: a picture, the words, and what is seen.
python tools/look-inside/scenes.py   ->  look-inside/img/mind-01.jpg ..., look-inside/data/scenes.json, look-inside/data/programs.json"""
import glob, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import imageio_ffmpeg
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import timing as T
OUT = os.path.join(ROOT, 'look-inside'); FF = imageio_ffmpeg.get_ffmpeg_exe()
P, AI, C = 'Pilot', 'The AI', 'Claude'
# start (a line, a line and a word, or seconds), picture at, [(who, words)], what is seen
S = [
 (0, 4.6, [(P, 's1', None, None)], 'A tiny spaceship with three bright engines flies toward a huge mind: a brain shape built of thin glowing amber layers, alone in dark space.'),
 (9.5, 13.4, [(P, 's2', None, None)], 'Inside, the ship flies down a tunnel of lit frames. Numbers float everywhere. One hangs in front of the ship: 0.0417, with a question mark.'),
 (15.25, 16.3, [(P, 's3', None, 'Texas!')], 'Hundreds of amber dots hang scattered in the dark in front of the ship. As the ship moves, they begin to line up.'),
 (('s3', 'texas'), 24.4, [(P, 's3', 'Texas!', None)], 'From exactly the right spot the dots form the shape of Texas, outlined in gold, with its name. Below it: a feature, one idea.'),
 (26.5, 30.6, [(P, 's4a', None, 'Watch.')], 'The question hangs in the air: The capital of the state containing Dallas is ... The word Dallas is red, the word capital is blue.'),
 (('s4a', 'watch'), 34.0, [(P, 's4a', 'Watch.', None)], 'Stands of light joined by glass pipes. A red city skyline named Dallas sends light to a golden Texas; a blue capitol dome named Capital lights up, too.'),
 (36.2, 38.4, [(AI, 'm1', None, None), (P, 's4b', None, None)], 'The two lights meet at a violet sign named Answer. It says Austin. The whole chain is lit: Dallas, Texas, Capital, Answer.'),
 (40.25, 44.2, [(P, 's5', None, 'Put')], 'The ship hovers over the Texas stand and lifts Texas out with a beam of light. The stand goes dark, and so do the pipes behind it.'),
 (('s5', 'put'), 46.6, [(P, 's5', 'Put', None)], 'A green California now stands where Texas was. New light runs from it toward the answer, together with the blue Capital.'),
 (48.1, 49.2, [(AI, 'm2', None, None)], 'The sign now says Sacramento.'),
 (50.75, 55.5, [(P, 's6', None, None)], 'Outside again. Colored chains of light, many circuits, shine all over the mind. The words: Mechanistic Interpretability.'),
 (58, 61.6, [(P, 's7a', None, None)], 'A small copy of the mind floats above a stand named The AI. The ship hovers in front of it, as if to ask it something.'),
 (64, 74.4, [(P, 's7b', None, None), (P, 's7d', None, None), (AI, 'm3', None, None)], 'The sum 36 + 59 = 95 is written in the air as in a school notebook, and then a small 1 appears on top, the 1 that is carried.'),
 (75.75, 80.6, [(P, 's7c', None, 'Another')], 'Inside, light runs from the question 36 + 59 to a fuzzy golden cloud on a stand named Rough guess: about 92.'),
 (('s7c', 'another'), 82.6, [(P, 's7c', 'Another', 'And')], 'A second path runs to a sharp blue 5 on a stand named Last digit: ends in 5. Both paths meet at the answer, 95.'),
 (('s7c', 'and'), 87.9, [(P, 's7c', 'And', None)], 'Both paths seen at once, and above them, faded, what the AI said: I carried the 1, with a question mark.'),
 (89.5, 98.4, [(P, 's8', None, None)], 'The ship shines a lamp over a dark plain of blue tiles and finds two red things, each caught under a glass dome: a made-up answer and a hidden goal.'),
 (100.05, 105.4, [(P, 's9', None, None)], 'A chessboard inside the mind. A cloud of gold dots sends beams down to a golden bishop and to squares on the board.'),
 (107.1, 109.6, [(P, 's10', None, None)], 'The ship flies past the mind. Behind it float many more minds, as far as one can see.'),
 (115.67, 125.4, [(C, 'k1', None, None)], 'Three stands: a light bulb for the idea, from a person; two curly brackets for the code, by Claude, an AI; a sound wave for the voice, from OpenAI.'),
 (127.2, 131.6, [(C, 'k2', None, None)], 'A crossed-out film camera, then pages and pages of the real code flow into a golden machine named Blender.'),
 (134.9, 138.2, [(C, 'k3', None, 'The giant')], 'A ball, a tube and a cone hang in the air. Copies of them, stretched, come together and become the spaceship.'),
 (('k3', 'giant'), 142.4, [(C, 'k3', 'The giant', None)], 'Wavy glowing slices drop onto one another and become the giant mind.'),
 (143.4, 146.6, [(C, 'k4', None, 'They')], 'The Texas dots seen from the side: a scattered cloud, stretched out in depth. Lines run from every dot to one film camera.'),
 (('k4', 'they'), 150.6, [(C, 'k4', 'They', None)], 'Seen from that camera, the same dots make Texas. Below: from the one right spot.'),
 (152.3, 156.4, [(C, 'k5', None, None)], 'The sound wave of the sentence that is being spoken, with each word and its time in seconds hanging above it.'),
 (160.2, 164.6, [(C, 'k6', None, 'These')], 'First try: a screen shows a giant yellow wall that covers half of the picture. It was meant to be a scanning beam.'),
 (('k6', 'these'), 167.0, [(C, 'k6', 'These', None)], 'First try: letters that look like gray concrete. Then the screens turn around and show the mended pictures.'),
 (172.05, 178.6, [(C, 'k7', None, None)], 'Four glowing strings named Dallas, Texas, Capital and Austin, with their notes D, F sharp, A and D. They swing together as a chord.'),
 (180.7, 183.2, [(C, 'k8', None, 'So')], 'A wall of small pictures: every picture of the film up to this moment.'),
 (('k8', 'so'), 188.4, [(C, 'k8', 'So', None)], 'The wall was the mind all along: the small pictures cover the whole giant brain shape. The title: Inside the Mind.') ]
text = {l['id']: l['text'] for l in json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8'))['lines']}
def part(i, a, b):
    s = text[i]; x = s.index(a) if a else 0; return s[x:s.index(b) if b else len(s)].strip()
scenes = []
for n, (at, pic, said, seen) in enumerate(S, 1):
    a = T.word(*at) - 0.25 if isinstance(at, tuple) else at
    scenes.append(dict(id='mind-%02d' % n, a=round(a, 2), pic=pic, making=a >= T.MAKING - 0.1, said=[[w, part(i, x, y)] for w, i, x, y in said], seen=seen))
for q, r in zip(scenes, scenes[1:]): assert q['a'] < r['a'] and q['a'] <= q['pic'] < r['a'] + 0.3, (q['id'], q['a'], q['pic'], r['a'])
def shot(s): subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-ss', str(s['pic']), '-i', os.path.join(ROOT, 'out', 'inside-the-mind-extended.mp4'), '-frames:v', '1', '-vf', 'scale=960:540', '-q:v', '4', os.path.join(OUT, 'img', s['id'] + '.jpg')], check=True)
if '--data' not in sys.argv:
    with ThreadPoolExecutor(4) as ex: list(ex.map(shot, scenes))
for s in scenes: del s['pic']
json.dump(scenes, open(os.path.join(OUT, 'data', 'scenes.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
files = sorted(glob.glob(os.path.join(ROOT, 'tools', '*.py')) + glob.glob(os.path.join(ROOT, 'tools', '*.sh')) + [os.path.join(ROOT, 'script.json'), os.path.join(OUT, 'js', 'mind.js')])
progs = [dict(path=os.path.relpath(f, ROOT).replace('\\', '/'), text=open(f, encoding='utf-8').read()) for f in files]
json.dump(progs, open(os.path.join(OUT, 'data', 'programs.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False)
for s in scenes: print(s['id'], s['a'], ' / '.join(w + ': ' + t for w, t in s['said'])[:150])
print(len(progs), 'programs', sum(len(p['text']) for p in progs), 'characters')
