"""blender -b -P blender/render.py -- --shot 3 --start 173 --end 279 --preset final --out frames
Builds ONE shot in a fresh scene and renders the requested frame range."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'lib')); sys.path.insert(0, HERE)
import bpy
import kit
from kit import *
import shots
import shots2

def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    o = dict(shot=1, start=None, end=None, preset='draft', out='frames', still=None)
    i = 0
    while i < len(a):
        k = a[i].lstrip('-'); o[k] = a[i + 1]; i += 2
    return o

def main():
    o = args(); n = int(o['shot']); preset = o['preset']
    tl = json.load(open(os.path.join(kit.ROOT, 'data', 'timeline.json')))
    words = json.load(open(os.path.join(kit.ROOT, 'data', 'words.json')))
    env = json.load(open(os.path.join(kit.ROOT, 'data', 'vo_env.json')))
    shot = tl['shots'][n - 1]
    sc = reset(preset)
    ctx = Ctx(shot, words, env, preset)
    shots.BUILD[n](ctx)
    finish_markers(ctx)
    f0 = int(o['start']) if o['start'] else shot['f0']; f1 = int(o['end']) if o['end'] else shot['f1']
    sc.frame_start, sc.frame_end = f0, f1
    sc.frame_step = PRESETS[preset]['step']
    out = os.path.join(o['out'], 'shot%02d' % n); os.makedirs(out, exist_ok=True)
    if o['still']:
        sc.frame_set(int(o['still'])); sc.render.filepath = os.path.join(o['out'], 'still_%02d_%s.png' % (n, o['still']))
        bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = os.path.join(out, 'f_'); bpy.ops.render.render(animation=True)

main()
