"""Inside the Mind: builds and renders one shot in Blender.
blender -b --factory-startup --python tools/film.py -- --shot 3 [--frames 500,520] [--part 0/2] [--percent 50] [--samples 32] [--out frames]
"""
import sys, os, math, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from kit import *
import timing as T, scenes, why, making
SHOTS = {k: v for m in (scenes, why, making) for k, v in vars(m).items() if k.startswith('shot')}


# ================================================================== run
A = argparse.ArgumentParser(); A.add_argument('--shot', type=int, required=True); A.add_argument('--frames'); A.add_argument('--part', default='0/1'); A.add_argument('--percent', type=int, default=100)
A.add_argument('--samples', type=int, default=48); A.add_argument('--out', default=os.path.join(T.ROOT, 'frames')); A.add_argument('--save'); A = A.parse_args(sys.argv[sys.argv.index('--') + 1:])
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
clock = time.time(); f0, f1 = T.frames(A.shot); cam = scene_setup(A.samples, A.percent, ray=A.shot in (4, 5, 8)); film = Film(f0, f1)
only = None if not A.frames else [int(x) for x in A.frames.split(',')] if ',' in A.frames else [round(float(A.frames[1:]) * FPS)] if A.frames[0] == '@' else [int(A.frames)]
SHOTS['shot%d' % A.shot](cam, film); print('built in %.1f s' % (time.time() - clock)); film.bake(only); print('baked at %.1f s' % (time.time() - clock))
i, n = map(int, A.part.split('/')); todo = only or list(range(f0, f1 + 1))[i::n]; os.makedirs(A.out, exist_ok=True); sc = bpy.context.scene
if A.save: bpy.ops.wm.save_as_mainfile(filepath=A.save)
for f in todo:
    p = os.path.join(A.out, 'f%04d.png' % f)
    if os.path.exists(p) and not only: continue
    c = time.time(); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME %d %.2f s' % (f, time.time() - c), flush=True)
