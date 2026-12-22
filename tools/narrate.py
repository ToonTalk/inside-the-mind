"""Record the narration with OpenAI and get the time of every word.
Usage: python tools/narrate.py [ids...]   (no ids = every line not yet recorded)
Reads OPENAI_API_KEY from the environment. Writes audio/raw/<id>.wav, audio/<id>.wav (trimmed), audio/words.json"""
import json, os, sys, urllib.request, uuid, wave, io
from concurrent.futures import ThreadPoolExecutor
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8'))
KEY = os.environ['OPENAI_API_KEY']

def post(url, data, ctype):
    r = urllib.request.Request(url, data=data, headers={'Authorization': 'Bearer ' + KEY, 'Content-Type': ctype})
    return urllib.request.urlopen(r, timeout=120).read()

def read(b):
    # streamed WAVs carry a false length in the header, so take everything after "data"
    sr = int.from_bytes(b[24:28], 'little'); i = b.index(b'data') + 8
    x = np.frombuffer(b[i:i + (len(b) - i) // 2 * 2], '<i2').astype(np.float32) / 32768
    return sr, x

def save(path, sr, x):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())

def one(l):
    raw = os.path.join(ROOT, 'audio', 'raw', l['id'] + '.wav')
    if not os.path.exists(raw) or l['id'] in sys.argv[1:]:
        v = S['voices'][l['who']]
        body = dict(model=S['model'], voice=v['voice'], input=l['text'], instructions=v['instructions'], response_format='wav')
        open(raw, 'wb').write(post('https://api.openai.com/v1/audio/speech', json.dumps(body).encode(), 'application/json'))
    sr, x = read(open(raw, 'rb').read())
    n = sr // 100
    e = np.sqrt(np.convolve(x * x, np.ones(n) / n, 'same'))
    k = np.where(e > 0.006)[0]
    x = x[max(0, k[0] - sr // 40): k[-1] + sr // 8]
    out = os.path.join(ROOT, 'audio', l['id'] + '.wav'); save(out, sr, x)
    b = uuid.uuid4().hex
    parts = b''
    for k_, v_ in (('model', 'whisper-1'), ('language', 'en'), ('response_format', 'verbose_json'), ('timestamp_granularities[]', 'word')):
        parts += f'--{b}\r\nContent-Disposition: form-data; name="{k_}"\r\n\r\n{v_}\r\n'.encode()
    parts += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode() + open(out, 'rb').read() + f'\r\n--{b}--\r\n'.encode()
    t = json.loads(post('https://api.openai.com/v1/audio/transcriptions', parts, 'multipart/form-data; boundary=' + b))
    return l['id'], dict(length=round(len(x) / sr, 3), heard=t['text'], words=[[w['word'], round(w['start'], 2), round(w['end'], 2)] for w in t.get('words', [])])

old = os.path.join(ROOT, 'audio', 'words.json'); res = json.load(open(old, encoding='utf-8')) if os.path.exists(old) else {}
with ThreadPoolExecutor(6) as ex:
    res.update(ex.map(one, [l for l in S['lines'] if l['id'] not in res or l['id'] in sys.argv[1:]]))
json.dump(res, open(os.path.join(ROOT, 'audio', 'words.json'), 'w', encoding='utf-8'), indent=1)
for l in S['lines']:
    r = res[l['id']]; print(l['id'], r['length'], '|', r['heard'])
    print('    ', ' '.join(f"{w}@{a}" for w, a, _ in r['words']))
print('total speech', round(sum(r['length'] for r in res.values()), 2))
