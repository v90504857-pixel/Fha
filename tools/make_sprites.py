"""Draw every character sprite as a transparent PNG (run once before rendering)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'shared'))
import numpy as np
from PIL import Image
import draw_lib as D
from spec import SPRITES, CLOSEUPS, CELL, FULL_SCALE

OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'sprites')
os.makedirs(OUT, exist_ok=True)

def blank(w0, h0, S):
    D.S, D.W0, D.H0 = S, w0, h0; D.W, D.H = w0 * S, h0 * S
    s = D.Sc.__new__(D.Sc); s.im = Image.new('RGBA', (D.W, D.H), (0, 0, 0, 0)); return s

def name(pose, expr, talk): return f"{pose}-{expr}{'-t' if talk else ''}"

def full(kind, pose, expr, talk):
    s = blank(CELL[0], CELL[1], FULL_SCALE)
    D.char(s, CELL[0] / 2, CELL[1] - 22, 300, kind, expr=expr, pose=pose, talk=talk)
    s.im.save(os.path.join(OUT, f"{kind}__{name(pose, expr, talk)}.png"))

def closeup(kind, expr, talk):
    s = blank(256, 256, 5)
    u = 5.3
    D.char(s, 128, 128 + 72 * u, 100 * u, kind, expr=expr, pose='chest', talk=talk)
    a = np.array(s.im); a[int((128 + 15.5 * u) * D.S):, :, 3] = 0       # head only: drop neck/arms
    s.im = Image.fromarray(a, 'RGBA')
    s.im.save(os.path.join(OUT, f"{kind}__close-{expr}{'-t' if talk else ''}.png"))

if __name__ == '__main__':
    only = sys.argv[1:]
    n = 0
    for kind, vs in SPRITES.items():
        if only and kind not in only: continue
        for pose, expr, talk in vs: full(kind, pose, expr, talk); n += 1
    for kind, vs in CLOSEUPS.items():
        if only and kind not in only: continue
        for expr, talk in vs: closeup(kind, expr, talk); n += 1
    print('sprites drawn:', n)
