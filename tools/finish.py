"""Put the frames, the sound and the captions together.
python tools/finish.py [frames folder] [output name]      the full film, with "why look inside" and "the making of"
The one-minute film (out/inside-the-mind.mp4) used frames 0-1365 from frames/, 1366-1439 from frames-one-minute-ending/, and audio/mix-one-minute.wav."""
import glob, os, subprocess, sys
import imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timing as T
ROOT = T.ROOT; FF = imageio_ffmpeg.get_ffmpeg_exe(); N = round(T.LENGTH * T.FPS)
frames = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'frames'); name = sys.argv[2] if len(sys.argv) > 2 else 'inside-the-mind-extended.mp4'
have = {int(os.path.basename(f)[1:5]) for f in glob.glob(os.path.join(frames, 'f*.png'))}; missing = sorted(set(range(N)) - have)
if missing: sys.exit('%d frames missing, first %s' % (len(missing), missing[:8]))
# chapters, so that a player can jump to each part
marks = [(0.0, 'Inside the mind'), (T.SHOT[7][0], 'Why look inside?'), (T.MAKING, 'The making of')]; meta = os.path.join(ROOT, 'audio', 'chapters.txt')
with open(meta, 'w', encoding='utf-8', newline='\n') as f:
    f.write(';FFMETADATA1\ntitle=Inside the Mind: what mechanistic interpretability is, why people do it, and how this film was made\ncomment=Narration: AI-generated voices (OpenAI). Written, built and scored in code by Claude.\n')
    for (a, t), b in zip(marks, [m[0] for m in marks[1:]] + [T.LENGTH]): f.write('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n' % (a * 1000, b * 1000, t))
look = 'vignette=angle=0.42,noise=alls=2:allf=t,fade=t=in:st=0:d=0.9,fade=t=out:st=%.2f:d=1.1,format=yuv420p' % (T.LENGTH - 1.1)
out = os.path.join(ROOT, 'out', name)
subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-framerate', '24', '-i', os.path.join(frames, 'f%04d.png'), '-i', os.path.join(ROOT, 'audio', 'mix.wav'),
    '-i', os.path.join(ROOT, 'out', 'inside-the-mind-extended.srt'), '-i', meta, '-map', '0:v', '-map', '1:a', '-map', '2:s', '-map_metadata', '3', '-map_chapters', '3', '-vf', look, '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-tune', 'film',
    '-af', 'volume=1.6dB,alimiter=limit=0.87:level=false', '-c:a', 'aac', '-b:a', '224k', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-disposition:s:0', '0', '-movflags', '+faststart', '-t', '%.3f' % T.LENGTH, out], check=True)
print(out, '%.1f MB, %d frames, %.2f s' % (os.path.getsize(out) / 1e6, N, T.LENGTH))
