import bpy, math, random
from mathutils import Vector
from kit import *
import props as P
import sets as S
from props import mats, wall_mat

BUILD = {}
def shot(n):
    def deco(fn): BUILD[n] = fn; return fn
    return deco

NIGHT_H, NIGHT_Z = (0.075, 0.09, 0.22), (0.008, 0.012, 0.055)
BLUE = (0.45, 0.55, 1.0)
RINGS = [(29.30, 0.12), (29.55, 0.12), (29.80, 0.12), (30.14, 0.8)]     # "three short, one long" (shared with the audio)

def night(ctx, moon_pos=(-16, 70, 24), stars=1.0, sun=0.9, sun_rot=(65, 0, -25)):
    sky(ctx, NIGHT_H, NIGHT_Z, stars)
    light('SUN', (0, 0, 20), BLUE, sun, 0.05, rot=tuple(math.radians(a) for a in sun_rot), name='moonlight')
    return moon(moon_pos, 5, cam=ctx.cam)

def graveyard_set(ctx, m, y0=3.0, trees=True, dusk=False):
    ground(y0 + 40, 140, 80, m['grass'], 0.22, 130)
    for (x, y, h, k, rot) in [(-4, 5, 1.1, 'arch', .1), (3.5, 6.5, 1.2, 'cross', -.1), (-9, 9, 1.0, 'arch', .2), (9, 8, 1.3, 'arch', -.15),
                              (-14, 13, 1.2, 'cross', 0), (14, 14, 1.0, 'arch', .1), (-2, 16, 1.4, 'arch', .05), (6, 19, 1.1, 'cross', .1)]:
        P.gravestone(m, x, y, 0.8, h, rot, k, z=0.05)
    P.fence(m, -22, 22, 24)
    if trees: P.dead_tree(m, -10, 20, 5.5, 1); P.dead_tree(m, 12, 26, 4.5, 2)
    hc = ((0.34, 0.2, 0.3), (0.24, 0.14, 0.26)) if dusk else ((0.045, 0.06, 0.15), (0.03, 0.04, 0.11))
    hills(70, hc[0], 3, 5, 1); hills(95, hc[1], 6, 8, 2); mist(30, -0.2, 2.6, (0.55, 0.3, 0.35) if dusk else (0.2, 0.25, 0.45), 0.18)

def grave_unit(ctx, m, cx, wd=6.0, glow=0.0, kind='husband', actor_h=1.9, lying=True, post_h=2.6):
    P.cutaway(m, cx, -1.9, wd - 0.4, 1.3, y=0.0, depth=3.0, soil_w=wd, top=0.0, bottom=-3.4)
    box((cx, 1.5, -0.04), (wd, 3.0, 0.08), m['grass']); box((cx, -0.45, -0.04), (wd, 1.0, 0.08), m['grass'])
    for i in range(10): sphere((cx + ctx.rng.uniform(-wd / 2, wd / 2), -0.03, ctx.rng.uniform(-3.2, -0.2)), ctx.rng.uniform(.03, .09), m['stone'], scale=(1, .4, .8), seg=8)
    piv, bell = P.bell_post(m, cx - 0.5, 0.25, 0.0, post_h, 1.0, ctx.cam)
    between((cx + 0.35, -0.1, -1.7), (cx + 0.15, 0.25, post_h - 0.55), 0.006, mat('string', (0.8, 0.75, 0.6), .7), 6)
    glow_card((cx + 0.15, 0.1, post_h - 0.5), 1.0 + glow * 2.5, (1, .7, .25), 1.0 + glow * 1.5, 'bg', ctx.cam)
    if glow: light('POINT', (cx, -1.0, post_h - 0.4), (1, .65, .25), 120 * glow, 0.2, shadow=False)
    a = Actor(ctx, kind, (cx + actor_h * 0.5, 0.9, -1.5), actor_h, tint=(0.8, 0.85, 1.0), shadow=False); a.root.rotation_euler[1] = math.radians(-90); a.set(0, 'down', 'calm')
    return piv

# ------------------------------------------------------------------------- 1
@shot(1)
def s1(ctx):
    m = mats(); night(ctx); cam = Cam(ctx, lens=40)
    graveyard_set(ctx, m)
    box((0, 1.5, -3.3), (14, 3.0, 0.2), m['soil']); box((0, 20, -3.6), (200, 80, 0.2), mat('deep', (0.01, 0.01, 0.015), 1))
    P.cutaway(m, 0, -1.9, 3.2, 1.3, y=0.0, depth=3.0, soil_w=12, top=0.0, bottom=-3.4)
    box((0, 1.5, -0.04), (12, 3.0, 0.08), m['grass']); box((0, -0.45, -0.04), (12, 1.0, 0.08), m['grass'])
    for i in range(34): sphere((ctx.rng.uniform(-6, 6), -0.03, ctx.rng.uniform(-3.2, -0.2)), ctx.rng.uniform(.03, .09), m['stone'], scale=(1, .4, .8), seg=8)
    piv, bell = P.bell_post(m, -0.55, 0.25, 0.0, 2.6, 1.0, ctx.cam)
    between((0.55, -0.1, -1.7), (0.1, 0.25, 2.1), 0.006, mat('string', (0.8, 0.75, 0.6), .7), 6)
    glow_card((0.1, 0.1, 2.2), 1.2, (1, .7, .25), 1.1, 'bellglow', ctx.cam); light('POINT', (0.1, -0.5, 2.3), (1, .65, .25), 70, 0.2, shadow=False)
    light('POINT', (0, -1.5, -1.6), (0.35, 0.5, 1.0), 110, 0.5, shadow=False)
    hb = Actor(ctx, 'husband', (1.0, 1.0, -1.55), 2.0, tint=(0.8, 0.85, 1.0), shadow=False); hb.root.rotation_euler[1] = math.radians(-90); hb.set(0, 'down', 'calm')
    swing(piv, ctx.W('bell'), ctx.W('bell') + 1.2, 9, 0, 0.55, axis=1); swing(piv, ctx.W('finger'), ctx.t1, 6, 0, 0.5, axis=1)
    cam.key(0.0, (1.4, -2.6, 2.4), (0.1, 0.2, 2.15), 55); cam.key(1.9, (0.9, -3.6, 1.0), (0.1, 0.2, 0.5), 42)
    cam.key(ctx.W('finger') + .1, (0.5, -5.2, -0.9), (0.3, 0.2, -1.6), 34); cam.key(ctx.t1, (0.4, -5.0, -1.1), (0.4, 0.2, -1.6), 34)
    grade(0.5, True)

# ------------------------------------------------------------------------- 2
@shot(2)
def s2(ctx):
    m = mats(); cam = Cam(ctx, lens=30); sky(ctx, (0.05, 0.06, 0.14), (0.02, 0.025, 0.07), 0, 1.0)
    win = (-1.6, 1.9, 1.3, 1.5); S.room(ctx, m, 8, 6, 3.2, win=win)
    S.moon_beam_into_room(ctx, win, 0, 6, 2800)
    S.bed(m, 0.4, 4.1); box((-2.1, 5.0, 0.35), (0.7, 0.7, 0.7), m['darkwood'], bevel=0.02); box((2.9, 5.7, 1.0), (0.12, 0.6, 1.4), m['darkwood'])
    c, fl, g, l = P.candle(m, (-2.1, 5.0, 0.72), ctx.cam); flicker(l, ctx.f0, ctx.f1, 28, 0.2, 2, 3)
    box((-3.2, 4.2, 0.2), (0.5, 0.5, 0.4), m['wood'], bevel=0.02); box((3.3, 3.0, 1.1), (0.1, 1.2, 2.2), m['darkwood'])
    light('AREA', (0, 0.5, 3.0), (0.55, 0.6, 1.0), 260, 6, rot=(math.radians(0), 0, 0), shadow=False)
    h = Actor(ctx, 'husband', (0.4, 4.7, 0.25), 2.0, tint=(0.8, 0.85, 1.0)); h.set(0, 'hold', 'sleepy'); h.set(ctx.W('scared') - .35, 'chest', 'scared'); h.alive(ctx.t0, ctx.t1)
    tc = card(ctx, 'thought_coffin', (1.9, 4.6, 2.5), 2.0, 1.31); show(tc, ctx.W('scared') - 0.2)
    cam.key(ctx.t0, (0.9, 0.0, 1.7), (0.3, 4.7, 1.3), 30); cam.key(ctx.t1, (0.5, 1.9, 1.65), (0.35, 4.7, 1.5), 34); cam.shake(ctx.t0, ctx.t1, 0.012)
    grade(0.55, True)

# ------------------------------------------------------------------------- 3
@shot(3)
def s3(ctx):
    m = mats(); night(ctx, sun=1.0); cam = Cam(ctx, lens=32); graveyard_set(ctx, m, trees=False)
    box((0, 1.5, -3.3), (30, 3.0, 0.2), m['soil']); box((0, 20, -3.6), (220, 80, 0.2), mat('deep', (0.01, 0.01, 0.015), 1))
    bells = []; kinds = ['husband', 'f1', 'f2', 'f3']
    for i, cx in enumerate((-9, -3, 3, 9)): bells.append(grave_unit(ctx, m, cx, 6.0, 1.0 if i == 2 else 0.0, kinds[i]))
    for piv, w in zip(bells, ('bell', 'top', 'string', 'bell')):
        t = ctx.W(w, 0, ctx.t0) if w != 'bell' else ctx.W('bell', 0, ctx.t0 + 1.0); swing(piv, t, t + 1.0, 8, 0, 0.5, axis=1)
    cam.key(ctx.t0, (-10.0, -5.0, 0.9), (-9.0, 0, -0.2), 32); cam.key(ctx.W('string') - 0.4, (2.8, -5.0, 0.5), (3.0, 0, -0.5), 32)
    cam.key(ctx.W('string') + 0.5, (3.0, -3.4, -0.3), (3.3, 0, -0.8), 38); cam.key(ctx.t1, (3.0, -3.2, -0.4), (3.3, 0, -0.9), 40)
    grade(0.5, True)

# ------------------------------------------------------------------------- 4
@shot(4)
def s4(ctx):
    m = mats(); night(ctx, (-22, 85, 32), sun=0.8, sun_rot=(70, 0, -20)); cam = Cam(ctx, lens=22)
    ground(20, 200, 90, m['grass'], 0.2, 100); hills(80, (0.045, 0.06, 0.15), 3, 6, 1); mist(40, -0.2, 3, (0.2, 0.25, 0.45), 0.2)
    piv, bell = P.bell_post(m, -0.4, 6.0, 0.0, 2.6, 3.0, ctx.cam)
    glow_card((1.6, 5.8, 6.3), 7.0, (1, .7, .25), 1.2, 'bellglow', ctx.cam); light('POINT', (1.6, 3.5, 6.2), (1, .65, .25), 800, 0.8, shadow=False)
    tw = (15, 34); box((tw[0], tw[1], 6.5), (5, 5, 13), m['stone'], bevel=0.05); prism((tw[0], tw[1], 13), 5.6, 5.6, 4.5, noisy('troof', (0.03, 0.03, 0.05), (0.1, 0.1, 0.14), 20, .5, .8, wave=True))
    cx, cz, cy = tw[0], 10.4, tw[1] - 2.55
    cyl((cx, cy, cz), 1.7, 0.2, emit('clockface', (0.95, 0.88, 0.6), 2.0), rot=(math.radians(90), 0, 0), verts=40)
    for k in range(12):
        a = k * math.pi / 6; box((cx + math.sin(a) * 1.45, cy - 0.15, cz + math.cos(a) * 1.45), (0.08, 0.05, 0.2), m['iron'], rot=(0, a, 0))
    hh = box((cx + math.sin(math.radians(60)) * 0.45, cy - 0.2, cz + math.cos(math.radians(60)) * 0.45), (0.12, 0.05, 0.95), m['iron'], rot=(0, math.radians(60), 0))
    box((cx, cy - 0.2, cz + 0.65), (0.08, 0.05, 1.35), m['iron'])
    sphere((-18, 76, 30.5), 7, emit('cloud', (0.035, 0.045, 0.1), 1.0), scale=(2.4, 0.5, 0.7))
    lm = emit('leaf', (0.22, 0.14, 0.07), 1.2)
    for i in range(18):
        o = plane((0, 0, 0), 0.22, 0.14, lm, rot=(ctx.rng.uniform(0, 3), ctx.rng.uniform(0, 3), 0)); ts = ctx.t0 + ctx.rng.uniform(0, 1.6); y = ctx.rng.uniform(1.0, 7.0); z = ctx.rng.uniform(0.6, 6.0)
        for k in range(6):
            u = k / 5; o.location = (9 - 18 * u, y + math.sin(u * 6) * 0.5, z + math.cos(u * 5 + i) * 0.8); o.rotation_euler = (ctx.rng.uniform(0, 6), ctx.rng.uniform(0, 6), 0); o.keyframe_insert('location', frame=F(ts + 1.2 * u)); o.keyframe_insert('rotation_euler', frame=F(ts + 1.2 * u))
        show(o, ts, ts + 1.25)
    tb = ctx.W('bell')
    swing(piv, tb, ctx.t1, 6, 30, 1.0, axis=1)
    cam.key(ctx.t0, (2.4, -1.6, 0.8), (0.9, 6.0, 5.2), 22); cam.key(ctx.W('ringing'), (1.6, 0.5, 1.6), (0.9, 6.0, 5.4), 20); cam.key(ctx.W('two') - 0.05, (1.2, 1.4, 2.0), (0.9, 6.0, 5.4), 19)
    cam.shake(ctx.t0, ctx.W('two'), 0.05)
    c2 = Cam(ctx, 'clock', 40); c2.key(ctx.W('two'), (11.5, 20, 9.4), (cx, cy, cz), 40); c2.key(ctx.t1, (12.7, 22.5, 10.0), (cx, cy, cz), 44); cut(ctx, c2, ctx.W('two'))
    grade(0.5, True)

# ------------------------------------------------------------------------- 5
@shot(5)
def s5(ctx):
    m = mats(); night(ctx, (-12, 70, 26), sun=0.7, sun_rot=(75, 0, -30)); cam = Cam(ctx, lens=34)
    ground(-20, 160, 60, m['grass'], 0.15, 80, -0.05); hills(60, (0.045, 0.06, 0.15), 3, 5, 1)
    sid = wall_mat('siding', (0.13, 0.08, 0.09), (0.36, 0.2, 0.18), 42)
    S.wallh(0, 0, 12, 8, (0, 3.5, 1.7, 1.8), sid, 0.3); 
    for dx, dz, sx, sz in ((0, 0.9, 1.9, 0.1), (0, -0.9, 1.9, 0.1), (-0.85, 0, 0.1, 1.8), (0.85, 0, 0.1, 1.8)): box((dx, -0.2, 3.5 + dz), (sx, 0.18, sz), m['wood'], bevel=0.01)
    box((0, -0.35, 2.55), (2.2, 0.3, 0.08), m['wood'], bevel=0.01)
    for sx in (-1, 1): box((sx * 1.35, -0.3, 3.5), (0.12, 0.08, 1.9), m['darkwood']); box((sx * 1.7, -0.5, 3.5), (0.8, 0.06, 1.8), m['darkwood'], rot=(0, 0, math.radians(sx * 10)), bevel=0.01)
    iw = wall_mat('wallpaper', (0.12, 0.07, 0.07), (0.28, 0.16, 0.15), 34); box((0, 3.2, 3.5), (12, 0.2, 8), iw); box((0, 1.6, 2.0), (12, 3.2, 0.2), m['darkwood']); box((0, 1.6, 6.0), (12, 3.2, 0.2), m['darkwood'])
    c, fl, g, l = P.candle(m, (1.1, 1.8, 2.7), ctx.cam); flicker(l, ctx.f0, ctx.f1, 60, 0.2, 2, 5); light('POINT', (0.2, 0.9, 3.8), (1, .6, .3), 70, 0.4, shadow=False)
    a = Actor(ctx, 'neighbor', (0, 1.0, 2.45), 1.7, tint=(1.0, 0.9, 0.85), rim=(1.0, 0.7, 0.4), shadow=False)
    a.set(ctx.t0, 'chest', 'sleepy'); a.set(ctx.W('decides'), 'shrug', 'calm'); a.set(ctx.W('faster') - 0.1, 'hold', 'scared'); a.alive(ctx.t0, ctx.t1)
    b = card(ctx, 'bubble_wind', (2.0, 0.5, 5.0), 1.9, 0.99); show(b, ctx.W('probably'), ctx.W('faster') - 0.1)
    wl = emit('wind', (0.75, 0.82, 1.0), 1.4)
    for i in range(10):
        o = plane((0, 0, 0), 1.6, 0.025, wl, rot=(math.radians(90), 0, 0)); ts = ctx.t0 + ctx.rng.uniform(0, 3.0); z = ctx.rng.uniform(1.0, 6.0)
        o.location = (7, -1.8, z); o.keyframe_insert('location', frame=F(ts)); o.location = (-7, -1.8, z + 0.3); o.keyframe_insert('location', frame=F(ts + 0.8)); show(o, ts, ts + 0.8)
    for i in range(4): box((-9 + i * 3.0, -16, 0.55), (0.6, 0.15, 1.1), m['stone'], bevel=0.03)
    tg = glow_card((-1.5, -16.5, 1.2), 1.6, (1, .75, .3), 1.8, 'tinybell', ctx.cam)
    for k, tt in enumerate((ctx.W('rings'), ctx.W('rings') + .6, ctx.W('faster'), ctx.W('faster') + .25, ctx.W('faster') + .5)):
        tg.scale = (1, 1, 1); tg.keyframe_insert('scale', frame=F(tt) - 1); tg.scale = (2.4, 2.4, 2.4); tg.keyframe_insert('scale', frame=F(tt)); tg.scale = (1, 1, 1); tg.keyframe_insert('scale', frame=F(tt) + 3)
    cam.key(ctx.t0, (0.4, -6.4, 3.7), (0, 0, 3.5), 36); cam.key(ctx.W('faster') - 0.15, (0.35, -6.1, 3.65), (0, 0, 3.5), 36); cam.key(ctx.W('faster') + 0.5, (0.0, -4.4, 3.5), (0.0, 1, 3.5), 40)
    cam.key(ctx.t1, (0.0, -4.0, 3.5), (0.0, 1, 3.5), 42); grade(0.55, True)

# ------------------------------------------------------------------------- 6
def porch_people(ctx, porches, rng):
    kinds = ['f3', 'f4', 'neighbor', 'f2', 'f1']
    for i, (px, py) in enumerate(porches):
        for k in range(2):
            a = Actor(ctx, kinds[(i * 2 + k) % 5], (px - 1.0 + k * 1.6 + rng.uniform(-.2, .2), py + 0.4 + rng.uniform(0, .3), 0.24), 1.5, tint=(0.95, 0.85, 0.8), rim=(1, .7, .4))
            a.set(0, *rng.choice([('hold', 'worry'), ('up', 'worry'), ('shrug', 'worry'), ('down', 'calm')])); a.alive(ctx.t0, ctx.t1, seed=i * 5 + k)

@shot(6)
def s6(ctx):
    m = mats(); night(ctx, (-14, 75, 26), sun=0.8); cam = Cam(ctx, lens=26)
    porches = S.street(ctx, m, 3, 7.5); porch_people(ctx, porches, ctx.rng)
    f1 = Actor(ctx, 'f1', (-1.9, 0.9, 0), 2.5, tint=(1.0, 0.92, 0.85), rim=(1, .7, .4)); f2 = Actor(ctx, 'f2', (1.9, 1.3, 0), 2.5, tint=(1.0, 0.92, 0.85), rim=(1, .7, .4), flip=False)
    f1.set(0, 'hold', 'angry'); f2.set(0, 'hold', 'angry')
    y0, y1 = ctx.W('you', 0), ctx.WE('check', 0); n0, n1 = ctx.W('no'), ctx.WE('check', 1)
    f1.set(y0 - 0.1, 'pointr', 'angry'); f1.talk(y0 - 0.05, y1, 'pointr', 'angry'); f1.set(y1 + .3, 'hold', 'angry')
    f2.set(n0 - 0.1, 'pointl', 'angry'); f2.talk(n0 - 0.05, n1, 'pointl', 'angry'); f2.set(n1 + .3, 'hold', 'angry'); f1.alive(ctx.t0, ctx.t1, seed=1); f2.alive(ctx.t0, ctx.t1, seed=2)
    show(card(ctx, 'bubble_youcheck', (-1.5, 0.8, 4.3), 1.9, 0.95), y0, y1 + 0.5); show(card(ctx, 'bubble_nocheck', (1.5, 1.2, 4.4), 1.9, 0.95), n0, n1 + 0.5)
    wide = ((0, -8.5, 2.0), (0, 8, 2.3)); cam.key(ctx.t0, *wide, 26); cam.key(y0 - 0.2, *wide, 26)
    cam.key(y0 + 0.02, (-0.6, -4.6, 1.9), (-1.9, 1.2, 2.0), 36); cam.key(y1 + 0.2, (-0.6, -4.6, 1.9), (-1.9, 1.2, 2.0), 36)
    cam.key(n0 - 0.12, (0.6, -4.6, 1.9), (1.9, 1.7, 2.0), 36); cam.key(n1 + 0.1, (0.6, -4.6, 1.9), (1.9, 1.7, 2.0), 36); cam.key(ctx.t1 - 0.05, *wide, 26)
    grade(0.5, True)

# ------------------------------------------------------------------------- 7
@shot(7)
def s7(ctx):
    m = mats(); night(ctx, (-14, 75, 26), sun=0.8); cam = Cam(ctx, lens=30)
    S.street(ctx, m, 3, 9.0)
    xa, xb = -7.0, 5.0; d = lambda t: xa + (xb - xa) * (t - ctx.t0) / (ctx.t1 - ctx.t0)
    gr = [Actor(ctx, 'f2', (xa - 1.5, 1.5, 0), 1.9, tint=(1, .9, .85), rim=(1, .7, .4)), Actor(ctx, 'doctor', (xa, 1.6, 0.35), 1.9, tint=(1, .9, .85), rim=(1, .7, .4)), Actor(ctx, 'f4', (xa + 1.5, 1.5, 0), 1.9, tint=(1, .9, .85), rim=(1, .7, .4))]
    gr[0].set(0, 'drag', 'angry'); gr[1].set(0, 'drag', 'scared'); gr[2].set(0, 'drag', 'angry')
    for a, off in zip(gr, (-1.5, 0, 1.5)):
        a.move(ctx.t0, (xa + off, a.base.y, a.base.z)); a.move(ctx.t1, (xb + off, a.base.y, a.base.z), interp='LINEAR'); a.alive(ctx.t0, ctx.t1, seed=int(off * 3 + 9))
    box((xa + 2.6, 1.3, 0.15), (0.5, 0.25, 0.3), noisy('bag', (0.15, 0.08, 0.04), (0.35, 0.2, 0.1), 12, .5, .6), bevel=0.03)
    dm = glow_mat('dust', (0.55, 0.45, 0.35), 0.8, 0.8)
    for i in range(12):
        t = ctx.t0 + 0.15 + i * 0.16; o = plane((d(t) + ctx.rng.uniform(-1, 1), 1.2, 0.25), 0.4, 0.4, dm, rot=(0, 0, 0)); o.constraints.new('TRACK_TO').target = ctx.cam
        o.constraints[0].track_axis = 'TRACK_Z'; o.constraints[0].up_axis = 'UP_Y'
        o.scale = (0.3, 0.3, 0.3); o.keyframe_insert('scale', frame=F(t)); o.scale = (1.8, 1.8, 1.8); o.keyframe_insert('scale', frame=F(t + 0.6)); show(o, t, t + 0.6)
    cam.key(ctx.t0, (xa + 0.3, -3.6, 0.8), (xa, 1.6, 1.0), 30); cam.key(ctx.t1, (xb + 0.3, -3.6, 0.8), (xb, 1.6, 1.0), 30); grade(0.5, True)

# ------------------------------------------------------------------------- 8
@shot(8)
def s8(ctx):
    m = mats(); cam = Cam(ctx, lens=40); sky(ctx, (0.05, 0.05, 0.12), (0.02, 0.02, 0.06), 0, 1.0)
    plane((0, 16, 4), 80, 40, emit('back', (0.03, 0.04, 0.09), 1.0), name='backdrop')
    cols = [(1, .62, .25), (1, .75, .4), (1, .55, .2), (0.9, .6, .35)]
    for i in range(40):
        c = cols[i % 4]; glow_card((ctx.rng.uniform(-9, 9), ctx.rng.uniform(9, 15), ctx.rng.uniform(0.2, 7)), ctx.rng.uniform(0.7, 2.0), c, 1.6, 'bokeh', ctx.cam, 0.6)
    for i in range(7): 
        a = Actor(ctx, ['f1', 'f3', 'f4', 'neighbor'][i % 4], (-5 + i * 1.7, 8, 0), 1.7, tint=(0.4, 0.35, 0.4), rim=(.5, .4, .3)); a.set(0, 'hold', 'worry')
    d = Actor(ctx, 'doctor', (0, 3.0, 0), 3.0, tint=(1, .92, .85), rim=(1, .7, .4), shadow=False)
    t0, t1 = ctx.W('bodies'), ctx.WE('myself'); d.set(ctx.t0, 'shrug', 'smirk'); d.talk(t0 - 0.05, t1, 'shrug', 'smirk'); d.alive(ctx.t0, ctx.t1)
    p1 = card(ctx, 'paper_blank', (1.15, 1.7, 1.55), 1.0, 1.31, rot=(math.radians(90), math.radians(-8), 0)); show(p1, ctx.t0, ctx.W('signed') + 0.01)
    p2 = card(ctx, 'paper_dead', (1.15, 1.7, 1.55), 1.0, 1.31, rot=(math.radians(90), math.radians(-8), 0)); show(p2, ctx.W('signed') + 0.01)
    p2.scale = (1.25, 1.64, 1); p2.keyframe_insert('scale', frame=F(ctx.W('signed')) + 1); p2.scale = (1.0, 1.31, 1); p2.keyframe_insert('scale', frame=F(ctx.W('signed')) + 5)
    cam.key(ctx.t0, (0.1, -1.6, 1.9), (0.1, 3, 2.1), 40); cam.key(ctx.t1, (0.3, -0.8, 1.75), (0.5, 3, 2.0), 40)
    cam.dof(4.6, 1.4, ctx.t0); cam.dof(2.4, 1.4, ctx.W('signed') - 0.25); cam.dof(2.4, 1.4, ctx.W('signed') + 0.1); grade(0.55, True)

# ------------------------------------------------------------------------- 9
@shot(9)
def s9(ctx):
    m = mats(); night(ctx, (-12, 75, 25), sun=0.8, sun_rot=(65, 0, 20)); cam = Cam(ctx, lens=28)
    ground(30, 160, 120, m['dirt'], 0.1, 100, -0.05); hills(70, (0.045, 0.06, 0.15), 3, 6, 1); mist(30, -0.1, 3, (0.2, 0.25, 0.45), 0.16)
    for x, c in ((-14, 0), (-7.5, 1), (11, 2)): P.house(m, x, 9, 5.4, 4.0, 3.4, [(0.42, 0.22, 0.2), (0.25, 0.35, 0.32), (0.3, 0.25, 0.4)][c], (0.08, 0.08, 0.1), lit=(1, 2) if c != 1 else (), cam=ctx.cam, seed=c + 3)
    wm = wall_mat('wifehouse', (0.2, 0.12, 0.1), (0.42, 0.28, 0.2), 30); y = 7.0
    S.wallh(0, y, 7, 3.4, (1.9, 1.7, 1.2, 1.3), wm, 0.3); box((-3.5, 9.0, 1.7), (0.3, 4.0, 3.4), wm); box((3.5, 9.0, 1.7), (0.3, 4.0, 3.4), wm); box((0, 11.0, 1.7), (7, 0.3, 3.4), wm)
    box((0, 9.0, -0.1), (7, 4.0, 0.2), m['darkwood']); box((0, 9.0, 3.5), (7.2, 4.2, 0.2), mat('ceil', (0.05, 0.04, 0.06), 1)); prism((0, 9.0, 3.6), 7.6, 4.6, 1.8, noisy('wroof', (0.05, 0.05, 0.07), (0.14, 0.12, 0.15), 30, .5, .8, wave=True))
    S.window_in(m, 1.9, y - 0.05, 1.7, 1.2, 1.3, lit=None, depth=0.2)
    box((-1.2, 5.6, 0.12), (3.4, 2.0, 0.24), m['wood'], bevel=0.02); box((-1.2, 4.55, 0.06), (1.8, 0.5, 0.12), m['stone'])
    for sx in (-1, 1): cyl((-1.2 + sx * 1.55, 4.8, 1.5), 0.07, 3.0, m['wood'], verts=8)
    box((-1.2, 4.8, 2.95), (3.6, 2.2, 0.14), m['darkwood'], bevel=0.02)
    S.chair(m, 0.0 - 0.7, 5.8); P.lantern(m, (-2.6, 4.9, 2.3), ctx.cam, power=40)
    box((-0.7, y - 0.05, 1.0), (0.95, 0.12, 2.0), m['darkwood'], bevel=0.01)
    S.moon_beam_into_room(ctx, (1.9, 1.7), y - 0.2, 4.0, 1300)
    S.shovel(m, -2.6, 10.7, 0.0, 0.25); box((-2.6, 10.85, 1.0), (0.95, 0.1, 2.0), m['darkwood']); box((-2.6, 10.8, 0.02), (0.85, 0.02, 0.03), emit('dl', (1, .7, .3), 12))
    light('AREA', (-2.6, 10.3, 0.05), (1, .6, .25), 30, 0.9, rot=(math.radians(-90), 0, 0), shadow=False)
    S.chair(m, 0.6, 9.9); box((0.6, 9.45, 0.8), (1.0, 0.7, 0.55), m['cloth'], bevel=0.06)
    w = Actor(ctx, 'wife', (0.6, 9.9, 0.3), 1.7, tint=(0.7, 0.75, 1.0), rim=(.5, .6, 1.0), shadow=False); w.set(ctx.t0, 'hold', 'worry'); w.alive(ctx.t0, ctx.t1)
    light('AREA', (0, 7.8, 3.0), (0.45, 0.5, 1.0), 25, 4, rot=(math.radians(180) - math.radians(40) , 0, 0), shadow=False)
    tp, tpo = ctx.W('porch'), ctx.W('dark')
    cam.key(ctx.t0, (-12, -6, 1.8), (-8, 9, 1.8), 26); cam.key(ctx.W('wife') + 0.3, (-8.5, -6.2, 1.8), (-5, 9, 1.8), 26)
    cam.key(tp, (-1.0, -3.8, 1.5), (-1.2, 6, 1.0), 28); cam.key(tpo - 0.5, (1.55, -1.5, 1.7), (1.9, 7, 1.7), 30)
    cam.key(tpo + 0.3, (1.7, 5.0, 1.7), (1.4, 9.5, 1.4), 30); cam.key(ctx.W('shovel') - 0.2, (1.2, 7.8, 1.35), (-1.2, 10.7, 0.8), 32)
    cam.key(ctx.W('shovel') + 0.35, (1.2, 7.8, 1.35), (-1.8, 10.8, 0.7), 32); cam.key(ctx.t1, (0.9, 6.9, 1.3), (0.6, 9.8, 1.15), 34); grade(0.55, True)
