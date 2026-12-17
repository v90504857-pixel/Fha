"""Bigger reusable sets built on kit/props: rooms, streets, wall-with-hole, carriage, etc."""
import bpy, math, random
from mathutils import Vector
from kit import *
import props as P
from props import mats, wall_mat

def wallh(cx, y, w, h, hole, m, thick=0.25, z0=0.0, name='wall'):
    """wall in the XZ plane at depth y with an optional rectangular hole (hx, hz, hw, hh)."""
    if hole is None:
        return [box((cx, y, z0 + h / 2), (w, thick, h), m, bevel=0.01, name=name)]
    hx, hz, hw, hh = hole; out = []
    xl, xr = cx - w / 2, cx + w / 2; hl, hr = hx - hw / 2, hx + hw / 2; hb, ht = hz - hh / 2, hz + hh / 2
    out.append(box(((xl + hl) / 2, y, z0 + h / 2), (hl - xl, thick, h), m, bevel=0.01))
    out.append(box(((hr + xr) / 2, y, z0 + h / 2), (xr - hr, thick, h), m, bevel=0.01))
    out.append(box((hx, y, (z0 + hb) / 2), (hw, thick, hb - z0), m, bevel=0.01))
    out.append(box((hx, y, (ht + z0 + h) / 2), (hw, thick, z0 + h - ht), m, bevel=0.01))
    return out

def glass(col, st):
    g = emit('glass', col, st); setp(g, 'shadow_method', 'NONE'); setp(g, 'use_backface_culling', False); return g

def window_in(m, x, y, z, w, h, lit=None, bars=True, depth=0.2):
    """window frame + glass in an existing hole (glass doesn't block moon light)."""
    plane((x, y + 0.02, z), w, h, glass(lit if lit else (0.05, 0.07, 0.18), 3.0 if lit else 0.5), name='glass')
    f = 0.07
    for dx, dz, sx, sz in ((0, h / 2, w + f, f), (0, -h / 2, w + f, f), (-w / 2, 0, f, h), (w / 2, 0, f, h)):
        box((x + dx, y - 0.02, z + dz), (sx, depth, sz), m['wood'], bevel=0.01)
    if bars:
        box((x, y - 0.02, z), (w, depth * 0.7, f * .8), m['wood']); box((x, y - 0.02, z), (f * .8, depth * 0.7, h), m['wood'])
    box((x, y - depth * 0.9, z - h / 2 - 0.06), (w + 0.3, 0.3, 0.06), m['wood'], bevel=0.01)

def room(ctx, m, w=8.0, d=6.0, h=3.2, wallc=((0.07, 0.06, 0.11), (0.16, 0.13, 0.22)), win=(1.8, 1.7, 1.3, 1.5), floor='darkwood', y0=0.0, door=None):
    """open-front room: floor, back wall (with window hole), side walls, ceiling. front (y<y0) left open for the camera."""
    wm = wall_mat('rwall', wallc[0], wallc[1], 18)
    box((0, y0 + d / 2, -0.1), (w + 1, d + 1, 0.2), m[floor], bevel=0.01)                      # floor
    wallh(0, y0 + d, w, h, win, wm, 0.25)                                                      # back wall
    box((-w / 2, y0 + d / 2, h / 2), (0.25, d, h), wm); box((w / 2, y0 + d / 2, h / 2), (0.25, d, h), wm)
    box((0, y0 + d / 2, h + 0.1), (w + 1, d + 1, 0.2), mat('ceil', (0.05, 0.04, 0.06), 1.0))
    box((0, y0 + d - 0.1, 0.1), (w, 0.1, 0.2), m['wood']); box((0, y0 + d - 0.1, h - 0.1), (w, 0.1, 0.2), m['wood'])
    if win: window_in(m, win[0], y0 + d + 0.02, win[1], win[2], win[3])
    if door:
        box((door, y0 + d - 0.05, 1.0), (1.0, 0.1, 2.0), m['darkwood'], bevel=0.01); box((door, y0 + d - 0.11, 0.02), (0.9, 0.02, 0.03), emit('doorlight', (1, .7, .3), 12))
        light('AREA', (door, y0 + d - 0.5, 0.05), (1, .6, .25), 25, 0.9, rot=(math.radians(-90), 0, 0), shadow=False)
    return wm

def moon_beam_into_room(ctx, win, y0, d, strength=900, col=(0.5, 0.6, 1.0), target=(0, 0, 0)):
    hx, hz = win[0], win[1]
    l = light('SPOT', (hx + 3.5, y0 + d + 5.0, hz + 3.0), col, strength, 0.2, spot=math.radians(26)); aim(l, (hx - 0.6, y0 + d - 2.5, 0.2)); l.data.spot_blend = 0.25
    beam((hx + 0.2, y0 + d - 0.05, hz + 0.3), (hx - 1.6, y0 + d - 2.8, 0.1), 1.5, 2.6, col, 0.12)
    return l

def street(ctx, m, n_house=3, y_h=9.0, seed=4, w=6.0):
    """night street: road, houses facing -Y, lanterns on porches, lamp posts, moon. returns list of porch centres."""
    ground(20, 140, 100, m['dirt'], 0.12, 90, -0.05)
    cols = [((0.42, 0.22, 0.2), (0.1, 0.08, 0.12)), ((0.25, 0.35, 0.32), (0.09, 0.09, 0.12)), ((0.45, 0.4, 0.2), (0.12, 0.07, 0.07)), ((0.3, 0.25, 0.4), (0.08, 0.08, 0.1))]
    porches = []
    xs = [(i - (n_house - 1) / 2) * (w + 1.3) for i in range(n_house)]
    for i, x in enumerate(xs):
        c = cols[i % 4]; P.house(m, x, y_h, w, 4.0, 3.4, c[0], c[1], lit=((i + 1) % 4, (i * 2) % 4), cam=ctx.cam, seed=seed + i); porches.append((x, y_h - 2 - 0.9))
    for k, x in enumerate((-9, 9)): P.street_lamp(m, x, 3.0, ctx.cam)
    P.fence(m, -26, 26, 18, 0, 1.1)
    hills(60, (0.05, 0.07, 0.16), 2, 6, 3); hills(85, (0.035, 0.045, 0.12), 5, 9, 4); mist(26, -0.1, 3.2, (0.2, 0.25, 0.45), 0.16)
    return porches

def carriage(m, x, y, z=0.0, s=1.0):
    body = noisy('carr', (0.03, 0.03, 0.05), (0.1, 0.08, 0.12), 8, 0.4, 0.6)
    box((x, y, z + 1.1 * s), (2.2 * s, 1.3 * s, 1.1 * s), body, bevel=0.05); box((x, y, z + 1.8 * s), (2.4 * s, 1.5 * s, 0.1 * s), body)
    box((x + 1.2 * s, y, z + 0.8 * s), (0.9 * s, 1.0 * s, 0.1 * s), body)
    for sx in (-0.8, 0.9):
        for sy in (-0.75, 0.75):
            cyl((x + sx * s, y + sy * s, z + 0.5 * s), 0.5 * s, 0.1 * s, m['wood'], rot=(math.radians(90), 0, 0), verts=20)
            cyl((x + sx * s, y + sy * s, z + 0.5 * s), 0.1 * s, 0.14 * s, m['iron'], rot=(math.radians(90), 0, 0), verts=10)
    # horse silhouette
    hb = mat('horse', (0.02, 0.02, 0.03), 0.8)
    sphere((x + 3.2 * s, y, z + 1.3 * s), 0.55 * s, hb, scale=(1.6, 0.8, 0.9)); cyl((x + 4.0 * s, y, z + 1.9 * s), 0.18 * s, 0.9 * s, hb, rot=(0, math.radians(35), 0), verts=10)
    sphere((x + 4.4 * s, y, z + 2.2 * s), 0.22 * s, hb, scale=(1.5, 0.8, 0.9))
    for lx in (2.7, 3.7): 
        for ly in (-0.2, 0.2): cyl((x + lx * s, y + ly * s, z + 0.55 * s), 0.07 * s, 1.1 * s, hb, verts=6)

def shovel(m, x, y, z, lean=0.25, s=1.0):
    hd = Vector((x, y, z + 1.4 * s)); ft = Vector((x - lean * 1.4 * s, y, z)); between(ft + Vector((0, 0, .02)), hd, 0.02 * s, m['wood'], 8)
    box((x - lean * 1.5 * s, y, z + 0.18 * s), (0.2 * s, 0.03 * s, 0.34 * s), m['iron'], rot=(0, math.radians(14), 0), bevel=0.01); box((x, y, z + 1.42 * s), (0.2 * s, 0.03 * s, 0.03 * s), m['wood'])

def bed(m, x, y, w=2.0, d=2.8):
    box((x, y, 0.25), (w, d, 0.3), m['darkwood'], bevel=0.03)
    box((x, y, 0.5), (w - 0.12, d - 0.14, 0.26), mat('mattress', (0.7, 0.68, 0.62), 0.95), bevel=0.06)
    box((x, y + d / 2, 0.9), (w, 0.12, 1.1), m['darkwood'], bevel=0.03)
    box((x, y - d / 2, 0.55), (w, 0.12, 0.6), m['darkwood'], bevel=0.03)
    box((x, y + d / 2 - 0.45, 0.72), (w * 0.7, 0.45, 0.16), mat('pillow', (0.8, 0.8, 0.75), 0.95), bevel=0.06)
    box((x, y - 0.5, 0.72), (w - 0.1, d * 0.62, 0.2), m['cloth'], bevel=0.08)      # blanket (covers his legs)

def table(m, x, y, w=2.2, d=1.2, h=0.78):
    box((x, y, h), (w, d, 0.07), m['wood'], bevel=0.015)
    for sx in (-1, 1):
        for sy in (-1, 1): box((x + sx * (w / 2 - .08), y + sy * (d / 2 - .08), h / 2), (0.08, 0.08, h), m['wood'])

def chair(m, x, y, rot=0.0, s=1.0):
    seat = box((x, y, 0.5 * s), (0.6 * s, 0.6 * s, 0.07 * s), m['wood'], bevel=0.01); back = box((x, y + 0.28 * s, 0.95 * s), (0.6 * s, 0.06 * s, 0.9 * s), m['wood'], bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1): box((x + sx * 0.26 * s, y + sy * 0.26 * s, 0.25 * s), (0.06 * s, 0.06 * s, 0.5 * s), m['wood'])
    return seat
