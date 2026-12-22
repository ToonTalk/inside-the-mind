"""Send a finished sound file to OpenAI's transcriber and compare what it hears with the script. python tools/check_sound.py <file>"""
import json, os, re, sys, uuid, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); f = sys.argv[1]; b = uuid.uuid4().hex; p = b''
for k, v in (('model', 'whisper-1'), ('language', 'en'), ('response_format', 'json')): p += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
p += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{os.path.basename(f)}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode() + open(f, 'rb').read() + f'\r\n--{b}--\r\n'.encode()
r = urllib.request.Request('https://api.openai.com/v1/audio/transcriptions', data=p, headers={'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY'], 'Content-Type': 'multipart/form-data; boundary=' + b})
heard = json.loads(urllib.request.urlopen(r, timeout=120).read())['text']; print('HEARD:', heard)
n = lambda s: re.findall(r"[a-z']+", s.lower()); want = n(' '.join(l['text'] for l in json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8'))['lines'])); got = n(heard)
import difflib
d = [x for x in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes() if x[0] != 'equal']
print(len(want), 'words in the script;', 'all heard' if not d else 'differences: ' + '; '.join(f"{want[a:b]} -> {got[c:e]}" for _, a, b, c, e in d))
