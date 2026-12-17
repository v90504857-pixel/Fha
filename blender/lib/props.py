"""Reusable 3D set pieces (graveyard, houses, rooms ...). Everything is built from code."""
import bpy, math, random
from mathutils import Vector
from kit import *

_M = {}
def M(name, fn):
    if name not in _M: _M[name] = fn()
    return _M[name]

def mats():
    return dict(
      grass=M('grass', lambda: noisy('grass', (0.025, 0.06, 0.07), (0.07, 0.14, 0.12), 2.2, 0.35, 0.9)),
      dirt=M('dirt', lambda: noisy('dirt', (0.10, 0.055, 0.03), (0.30, 0.16, 0.08), 1.6, 0.6, 0.95)),
      soil=M('soil', lambda: noisy('soil', (0.12, 0.07, 0.04), (0.38, 0.22, 0.12), 5, 0.8, 0.95)),
      stone=M('stone', lambda: noisy('stone', (0.20, 0.21, 0.25), (0.46, 0.48, 0.52), 6, 0.9, 0.8)),
      wood=M('wood', lambda: noisy('wood', (0.16, 0.09, 0.05), (0.36, 0.22, 0.12), 9, 0.5, 0.7, wave=True)),
      darkwood=M('darkwood', lambda: noisy('darkwood', (0.06, 0.035, 0.025), (0.17, 0.10, 0.06), 9, 0.5, 0.7, wave=True)),
      iron=M('iron', lambda: mat('iron', (0.03, 0.03, 0.04), 0.45, 0.9)),
      brass=M('brass', lambda: mat('brass', (0.95, 0.68, 0.18), 0.28, 1.0, (1.0, 0.6, 0.1), 0.25)),
      plaster=M('plaster', lambda: noisy('plaster', (0.55, 0.48, 0.38), (0.72, 0.64, 0.5), 7, 0.3, 0.9)),
      paper=M('paper', lambda: mat('paper', (0.9, 0.86, 0.72), 0.9)),
      cloth=M('cloth', lambda: noisy('cloth', (0.22, 0.18, 0.3), (0.34, 0.28, 0.44), 30, 0.3, 0.95)),
      white=M('white', lambda: mat('white', (0.85, 0.85, 0.8), 0.9)),
      wax=M('wax', lambda: mat('wax', (0.9, 0.85, 0.7), 0.6, 0, (1, 0.8, 0.5), 0.1)),
      coffin=M('coffin', lambda: noisy('coffin', (0.10, 0.05, 0.03), (0.25, 0.13, 0.07), 8, 0.4, 0.55, wave=True)),
    )

def wall_mat(name, c1, c2, scale=24):
    return noisy(name, c1, c2, scale, 0.15, 0.9, wave=True)

# ---------------------------------------------------------------- graveyard
def gravestone(m, x, y, w=0.7, h=1.0, rot=0.0, kind='arch', z=0.0):
    t = 0.16
    if kind == 'cross':
        a = box((x, y, z + h / 2), (t, t, h), m['stone'], bevel=0.02); b = box((x, y, z + h * 0.68), (w, t, t), m['stone'], bevel=0.02)
        for o in (a, b): o.rotation_euler[2] = rot
        return a
    a = box((x, y, z + h / 2), (w, t, h), m['stone'], bevel=0.03); a.rotation_euler[2] = rot
    c = cyl((x, y, z + h), w / 2, t, m['stone'], rot=(math.radians(90), 0, rot)); 
    return a

def fence(m, x0, x1, y, z=0.0, h=1.0, step=0.28):
    post = cyl((x0, y, z + h / 2), 0.025, h, m['iron'], verts=6); tip = cyl((x0, y, z + h + 0.05), 0.04, 0.12, m['iron'], verts=6, r2=0.0)
    n = int((x1 - x0) / step) + 1
    for i in range(1, n):
        dup(post, (x0 + i * step, y, z + h / 2)); dup(tip, (x0 + i * step, y, z + h + 0.05))
    for zz in (z + h * 0.2, z + h * 0.8): box(((x0 + x1) / 2, y, zz), (x1 - x0, 0.03, 0.04), m['iron'])

def bell_post(m, x, y, z=0.0, h=2.4, s=1.0, cam=None):
    """iron post with an arm and a hanging brass bell. returns (pivot_empty, bell_obj)."""
    cyl((x, y, z + h / 2), 0.05 * s, h, m['iron'], verts=8)
    box((x + 0.35 * s, y, z + h), (0.8 * s, 0.05 * s, 0.05 * s), m['iron'])
    piv = empty((x + 0.65 * s, y, z + h), 'bellpivot')
    prof = [(0.0, 0.0), (0.12, -0.01), (0.2, -0.12), (0.27, -0.3), (0.33, -0.42), (0.36, -0.46), (0.0, -0.46)]
    b = lathe([(px, pz) for px, pz in [(0.0, 0.02), (0.07, 0.0), (0.13, -0.08), (0.19, -0.2), (0.24, -0.33), (0.30, -0.42), (0.31, -0.45)]], (0, 0, 0), m['brass'], scale=s * 1.0)
    parent(b, piv); b.location = (0, 0, -0.02 * s)
    cl = sphere((0, 0, -0.46 * s), 0.05 * s, m['iron']); parent(cl, piv); cl.location = (0, 0, -0.46 * s)
    return piv, b

def dead_tree(m, x, y, h=4.0, seed=1):
    r = random.Random(seed); mt = m['darkwood']
    cyl((x, y, h / 2), 0.22 * h / 4, h, mt, r2=0.05, verts=8)
    def branch(p, d, ln, rad, lvl):
        e = Vector(p) + Vector(d) * ln; between(p, e, rad, mt, 6)
        if lvl > 0:
            for _ in range(2):
                nd = Vector((d[0] + r.uniform(-.7, .7), d[1] + r.uniform(-.2, .2), d[2] * .6 + r.uniform(.1, .5))).normalized()
                branch(e, nd, ln * .7, rad * .65, lvl - 1)
    for k in range(3):
        a = r.uniform(0, math.tau); branch((x, y, h * (0.55 + k * 0.14)), (math.cos(a), 0.2 * math.sin(a), 0.6), h * .3, 0.06 * h / 4, 2)

def lantern(m, loc, cam, col=(1.0, 0.62, 0.25), power=60, glow=1.4):
    x, y, z = loc
    box((x, y, z), (0.14, 0.14, 0.2), emit('lant', col, 6), bevel=0.01); box((x, y, z + 0.13), (0.18, 0.18, 0.04), m['iron']); box((x, y, z - 0.12), (0.17, 0.17, 0.03), m['iron'])
    l = light('POINT', (x, y - 0.1, z), col, power, 0.12, shadow=False, name='lantlight'); glow_card((x, y - 0.12, z), glow, col, 1.6, 'lglow', cam, 2.0)
    return l

def candle(m, loc, cam, h=0.18):
    x, y, z = loc
    c = cyl((x, y, z + h / 2), 0.025, h, m['wax'], verts=12); box((x, y, z - 0.01), (0.12, 0.12, 0.02), m['brass'])
    fl = sphere((x, y - 0.01, z + h + 0.035), 0.016, emit('flame', (1, .7, .25), 14), scale=(1, 1, 2.2), seg=10, name='flame')
    g = glow_card((x, y - 0.03, z + h + 0.04), 0.7, (1, .6, .25), 1.8, 'cglow', cam, 2.2)
    l = light('POINT', (x, y - 0.06, z + h + 0.08), (1, .62, .28), 28, 0.05, name='candlelight'); return c, fl, g, l

def window(m, x, y, z, w=1.0, h=1.4, wall_col=None, night=True, depth=0.14, frame=0.06, lit=None, cross=True):
    """a window frame with glass (emissive: lit=(r,g,b) or night-blue)."""
    fm = m['wood']; glass = emit('glass', lit if lit else (0.07, 0.1, 0.22), 2.2 if lit else 0.7)
    plane((x, y, z), w, h, glass, name='glass')
    for dx, dz, sx, sz in ((0, h / 2, w + frame * 2, frame), (0, -h / 2, w + frame * 2, frame), (-w / 2, 0, frame, h), (w / 2, 0, frame, h)):
        box((x + dx, y - depth / 2, z + dz), (sx, depth, sz), fm, bevel=0.01)
    if cross:
        box((x, y - depth / 2, z), (w, depth * 0.6, frame * 0.7), fm); box((x, y - depth / 2, z), (frame * 0.7, depth * 0.6, h), fm)
    box((x, y - depth - 0.03, z - h / 2 - frame * 1.3), (w + 0.28, 0.2, 0.05), fm, bevel=0.01)

def house(m, x, y, w=5.0, d=4.0, h=3.4, wall=(0.4, 0.3, 0.25), roof=(0.12, 0.1, 0.13), lit=(0, 3), porch=True, cam=None, seed=1, door_col=(0.25, 0.1, 0.08)):
    r = random.Random(seed); wm = wall_mat('wall%d' % seed, tuple(c * 0.75 for c in wall), wall, 26)
    box((x, y, h / 2), (w, d, h), wm, bevel=0.02)
    rm = noisy('roof%d' % seed, roof, tuple(c * 2.2 for c in roof), 30, 0.5, 0.8, wave=True)
    prism((x, y, h - 0.02), w + 0.5, d + 0.5, 1.6, rm)
    box((x + w * 0.3, y + d * 0.1, h + 1.7), (0.5, 0.5, 1.4), m['stone'], bevel=0.02)
    for i, px in enumerate((-0.28, 0.28)):
        for j, pz in enumerate((0.3, 0.72)):
            on = (i * 2 + j) in lit
            gl = (1.0, 0.66, 0.3) if on else None
            wx = x + w * px; wz = h * pz
            window(m, wx, y - d / 2 - 0.01, wz, 0.8, 0.9, lit=gl, depth=0.1)
            if on: light('POINT', (wx, y - d / 2 - 0.6, wz), (1, 0.62, 0.28), 90, 0.3, shadow=False)
    dx = x + (0 if not porch else 0); box((dx, y - d / 2 - 0.02, 1.0), (0.9, 0.08, 2.0), noisy('door%d' % seed, door_col, tuple(c * 2 for c in door_col), 14, 0.4, 0.7, wave=True), bevel=0.01)
    if porch:
        box((x, y - d / 2 - 0.9, 0.12), (w * 0.8, 1.8, 0.24), m['wood'], bevel=0.02)
        box((x, y - d / 2 - 1.9, 0.05), (w * 0.5, 0.5, 0.1), m['stone'], bevel=0.01)
        for sx in (-1, 1):
            cyl((x + sx * w * 0.38, y - d / 2 - 1.7, 1.4), 0.07, 2.6, m['wood'], verts=8)
        box((x, y - d / 2 - 1.7, 2.75), (w * 0.84, 2.0, 0.14), rm, bevel=0.02)
        for sx in (-1, 1):
            box((x + sx * w * 0.19, y - d / 2 - 1.72, 0.62), (w * 0.34, 0.04, 0.05), m['wood']); 
        if cam is not None: lantern(m, (x + w * 0.3, y - d / 2 - 1.5, 2.1), cam, power=50)

def street_lamp(m, x, y, cam, h=3.6):
    cyl((x, y, h / 2), 0.06, h, m['iron'], verts=8); box((x, y, h), (0.3, 0.3, 0.4), emit('lamp', (1, .75, .4), 5), bevel=0.02); box((x, y, h + 0.25), (0.42, 0.42, 0.08), m['iron'])
    light('POINT', (x, y - 0.3, h - 0.1), (1, .7, .35), 260, 0.25, shadow=False); glow_card((x, y - 0.35, h), 2.6, (1, .7, .35), 1.6, 'sl', cam, 2.2)

def sticks_to_papers(ctx, n, area, z0, z1, t0, t1, seed=3):
    """falling IOU papers (small flat quads)."""
    r = random.Random(seed); out = []
    pm = emit('iou', (0.9, 0.85, 0.65), 0.9)
    for i in range(n):
        o = plane((0, 0, 0), 0.22, 0.28, pm, rot=(r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3)), name='iou')
        ts = t0 + (t1 - t0) * r.uniform(0, 0.6); te = ts + (t1 - t0) * r.uniform(0.3, 0.4)
        x = r.uniform(area[0], area[1]); y = r.uniform(area[2], area[3])
        for k in range(7):
            u = k / 6; o.location = (x + math.sin(u * 7 + i) * 0.35, y + math.cos(u * 5 + i) * 0.2, z0 + (z1 - z0) * u); o.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))
            o.keyframe_insert('location', frame=F(ts + (te - ts) * u)); o.keyframe_insert('rotation_euler', frame=F(ts + (te - ts) * u))
        show(o, ts, te); out.append(o)
    return out

def cutaway(m, cx, cz, w=3.2, hgt=1.3, y=0.0, depth=2.4, soil_w=10.0, top=0.0, bottom=-3.4, with_coffin=True, lit=None):
    """a soil block seen from the front with a rectangular cavity (cx,cz). returns the coffin centre."""
    sm = m['soil']; x0, x1 = cx - soil_w / 2, cx + soil_w / 2
    cl, cr = cx - w / 2, cx + w / 2; ct, cb = cz + hgt / 2, cz - hgt / 2
    box(((x0 + cl) / 2, y + depth / 2, (top + bottom) / 2), (cl - x0, depth, top - bottom), sm, bevel=0.03)
    box(((cr + x1) / 2, y + depth / 2, (top + bottom) / 2), (x1 - cr, depth, top - bottom), sm, bevel=0.03)
    box((cx, y + depth / 2, (top + ct) / 2), (w, depth, top - ct), sm, bevel=0.03)
    box((cx, y + depth / 2, (cb + bottom) / 2), (w, depth, cb - bottom), sm, bevel=0.03)
    box((cx, y + depth - 0.1, cz), (w + 0.1, 0.2, hgt + 0.1), mat('cavity', (0.04, 0.025, 0.02), 1.0))
    if with_coffin:
        cm = m['coffin']; ch = hgt * 0.55; cw = w * 0.82; yy = y + depth * 0.55
        box((cx, yy, cz - hgt * 0.22), (cw, depth * 0.5, 0.08), cm, bevel=0.02)                # floor
        box((cx, yy + depth * 0.24, cz - hgt * 0.22 + ch / 2), (cw, 0.08, ch), cm, bevel=0.02)   # back wall
        for sx in (-1, 1): box((cx + sx * cw / 2, yy, cz - hgt * 0.22 + ch / 2), (0.08, depth * 0.5, ch), cm, bevel=0.02)
        box((cx, yy, cz - hgt * 0.22 + 0.05), (cw - 0.1, depth * 0.46, 0.04), mat('lining', (0.25, 0.04, 0.06), 0.9))
    return Vector((cx, y + depth * 0.5, cz - hgt * 0.22 + 0.1))
