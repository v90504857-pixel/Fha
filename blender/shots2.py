import bpy, math, random
from mathutils import Vector
from kit import *
import props as P
import sets as S
from props import mats, wall_mat
from shots import shot, night, graveyard_set, RINGS, BLUE, NIGHT_H, NIGHT_Z

def wife_room(ctx, m, candle_t=None):
    S.room(ctx, m, 8, 6, 3.2, win=(1.8, 1.7, 1.3, 1.5), door=-2.6)
    S.moon_beam_into_room(ctx, (1.8, 1.7), 0, 6, 2600)
    S.shovel(m, -2.5, 5.7, 0.0, 0.25); S.table(m, -0.4, 3.2, 1.0, 0.7, 0.62)
    c, fl, g, l = P.candle(m, (-0.4, 3.2, 0.66), ctx.cam); flicker(l, ctx.f0, ctx.f1, 30, 0.22, 2, 4)
    S.chair(m, 0.9, 3.5); box((0.9, 3.0, 0.8), (1.0, 0.7, 0.55), m['cloth'], bevel=0.06)
    light('AREA', (0, 0.5, 3.0), (0.55, 0.6, 1.0), 240, 6, rot=(0, 0, 0), shadow=False)
    return c, fl, g, l

# ------------------------------------------------------------------------- 10
@shot(10)
def s10(ctx):
    m = mats(); cam = Cam(ctx, lens=45); sky(ctx, (0.04, 0.04, 0.1), (0.02, 0.02, 0.06), 0, 1.0)
    box((0, 6, 2), (16, 0.2, 9), wall_mat('w10', (0.08, 0.05, 0.07), (0.2, 0.12, 0.15), 30)); light('AREA', (0, 0, 3), (0.6, 0.65, 1.0), 300, 6, rot=(0, 0, 0), shadow=False)
    face = plane((0, 3.0, 1.9), 3.7, 3.7, image_card_mat('close', os.path.join(SPR, 'wife__close-worry.png'), 1.0, (0.8, 0.85, 1.0)))
    for tt in (ctx.t0, ctx.t0 + 0.6, ctx.t0 + 1.2, ctx.t1): kf(face, 'scale', tt, (3.7 * (1.0 + 0.012 * math.sin(tt * 3)), 3.7 * (1.0 + 0.012 * math.sin(tt * 3 + 1)), 1), interp='BEZIER')
    bellp = empty((1.5, 2.6, 3.9), 'bellp'); b = lathe([(0.0, 0.02), (0.07, 0.0), (0.13, -0.08), (0.19, -0.2), (0.24, -0.33), (0.30, -0.42), (0.31, -0.45)], (0, 0, 0), m['brass'], scale=1.0); b.parent = bellp
    gc = glow_card((1.5, 2.7, 3.65), 1.0, (1, .7, .25), 1.2, 'bg', ctx.cam)
    hand = sphere((-1.3, 2.2, 0.55), 0.16, mat('hand', (0.95, 0.93, 0.88), 0.8), seg=16); bx = box((-1.3, 2.3, 0.3), (1.2, 0.5, 0.12), m['wood'], bevel=0.02)
    for t, dur in RINGS:
        swing(bellp, t, t + dur + 0.25, 22, 0, 0.18 if dur < 0.3 else 0.3, axis=1)
        for dt, z in ((0, 0.74), (0.07, 0.55)): kf(hand, 'location', t + dt, (-1.3, 2.2, z), interp='BEZIER')
        rg = glow_card((1.5, 2.65, 3.6), 0.6, (1, .8, .3), 2.2, 'ring', ctx.cam, 0.7); show(rg, t, t + max(dur, 0.2) + 0.2)
        rg.scale = (1, 1, 1); rg.keyframe_insert('scale', frame=F(t)); rg.scale = (5, 5, 5) if dur < 0.3 else (9, 9, 9); rg.keyframe_insert('scale', frame=F(t + max(dur, 0.2) + 0.2))
        for k in range(3): cam.shake(t, t + 0.3, 0.05, 1, k + 1) if False else None
    cam.key(ctx.t0, (0.0, -0.8, 1.95), (0.0, 3.0, 2.05), 40); cam.key(ctx.t1, (0.0, 0.6, 2.0), (0.0, 3.0, 2.0), 46); cam.shake(ctx.t0, ctx.t1, 0.015); grade(0.6, True)

# ------------------------------------------------------------------------- 11
@shot(11)
def s11(ctx):
    m = mats(); cam = Cam(ctx, lens=32); sky(ctx, (0.55, 0.38, 0.22), (0.3, 0.2, 0.12), 0, 1.0)
    S.room(ctx, m, 8, 6, 3.2, wallc=((0.32, 0.2, 0.12), (0.62, 0.45, 0.28)), win=(2.4, 1.8, 1.3, 1.4))
    light('SUN', (0, 0, 20), (1, .8, .55), 1.5, 0.1, rot=(math.radians(70), 0, math.radians(30)), name='sunlight')
    P.lantern(m, (0, 3.4, 2.7), ctx.cam, power=420, glow=2.2); light('AREA', (0, 0.5, 3.0), (1, .8, .55), 300, 6, rot=(0, 0, 0), shadow=False)
    S.table(m, 0, 3.8, 2.6, 1.0, 0.8); [box((x, 5.7, 1.6), (0.9, 0.3, 0.06), m['wood']) for x in (-2, 0.4)]; [sphere((x, 5.6, 1.78), 0.14, mat('jar', (0.6, 0.3, 0.2), .5)) for x in (-2.3, -1.9, 0.1, 0.5)]
    pm = mat('bell', (0.95, 0.68, 0.18), 0.3, 1.0, (1, .6, .1), 0.3)
    bellp = empty((0.0, 3.8, 1.18), 'bp'); b = lathe([(0.0, 0.02), (0.07, 0.0), (0.13, -0.08), (0.19, -0.2), (0.24, -0.33), (0.30, -0.42), (0.31, -0.45)], (0, 0, 0), pm, scale=0.6); b.parent = bellp; bellp.location = (0, 3.8, 1.2)
    between((-0.9, 3.5, 1.1), (0.0, 3.8, 1.17), 0.006, mat('str', (0.85, 0.8, 0.6), .7), 6)
    hu = Actor(ctx, 'husband', (-1.5, 3.4, 0), 1.9, tint=(1, .9, .75), rim=(1, .7, .4)); wf = Actor(ctx, 'wife', (1.4, 3.6, 0), 1.9, tint=(1, .9, .75), rim=(1, .7, .4))
    hu.set(ctx.t0, 'hold', 'grin'); wf.set(ctx.t0, 'hold', 'grin'); hu.alive(ctx.t0, ctx.W('wait')); wf.alive(ctx.t0, ctx.W('wait'))
    tw = ctx.W('wait')
    for k in range(3):
        tt = ctx.t0 + 0.35 + k * 0.5; hu.move(tt, (-1.5, 3.4, 0)); hu.move(tt + 0.12, (-1.8, 3.4, 0)); hu.move(tt + 0.3, (-1.5, 3.4, 0)); swing(bellp, tt + 0.1, tt + 0.5, 14, 0, 0.25, axis=1)
    show(card(ctx, 'bubble_practiced', (1.3, 3.2, 3.2), 2.2, 1.0), tw)
    cam.key(ctx.t0, (0.0, -0.8, 1.7), (0.0, 3.8, 1.3), 30); cam.key(tw - 0.05, (0.0, -0.4, 1.7), (0.0, 3.8, 1.5), 32); cam.key(tw + 0.12, (0.2, 0.6, 1.9), (0.3, 3.8, 2.0), 52); cam.key(ctx.t1, (0.2, 0.55, 1.9), (0.3, 3.8, 2.0), 54)
    grade(0.65, True, sepia=1.0)

# ------------------------------------------------------------------------- 12
@shot(12)
def s12(ctx):
    m = mats(); cam = Cam(ctx, lens=30); sky(ctx, (0.95, 0.5, 0.35), (0.18, 0.14, 0.34), 0.0, 1.0)
    light('SUN', (0, 0, 20), (1, .62, .42), 2.4, 0.08, rot=(math.radians(80), 0, math.radians(-30)), name='dusk'); graveyard_set(ctx, m, dusk=True)
    sphere((6, 70, 6), 5, emit('sun', (1, .6, .3), 6)); glow_card((6, 69, 6), 40, (1, .5, .25), 1.4, 'sunglow', ctx.cam)
    box((0, 1.5, -3.3), (14, 3.0, 0.2), m['soil']); box((0, 20, -3.6), (200, 80, 0.2), mat('deep', (0.01, 0.01, 0.015), 1))
    P.cutaway(m, 0, -1.9, 3.6, 1.3, y=0.0, depth=3.0, soil_w=12, top=0.0, bottom=-3.4)
    box((0, 1.5, -0.04), (12, 3.0, 0.08), m['grass']); box((0, -0.45, -0.04), (12, 1.0, 0.08), m['grass'])
    P.lantern(m, (1.2, 0.8, -1.95), ctx.cam, power=160, glow=1.3); box((-1.2, 0.9, -2.05), (0.5, 0.25, 0.2), mat('bread', (0.75, 0.5, 0.2), 0.8), bevel=0.05)
    hb = Actor(ctx, 'husband', (1.0, 1.1, -1.55), 2.0, tint=(1.0, 0.9, 0.8), rim=(1, .7, .4), shadow=False); hb.root.rotation_euler[1] = math.radians(-90); hb.set(ctx.t0, 'chest', 'grin')
    xs = (-2.7, -1.0, 1.3, 2.9); kinds = ('f1', 'f2', 'f3', 'f4')
    for x, k in zip(xs, kinds):
        a = Actor(ctx, k, (x, 1.3, 0), 1.9, tint=(1.0, 0.85, 0.75), rim=(1, .6, .4)); a.set(ctx.t0, 'up', 'angry'); a.alive(ctx.t0, ctx.t1, seed=int(x * 3))
        card(ctx, 'paper_iou', (x + 0.5, 1.2, 1.75), 0.42, 0.55, rot=(math.radians(90), math.radians(10), 0))
    P.sticks_to_papers(ctx, 14, (-3.5, 3.5, 0.9, 1.5), 3.5, 0.4, ctx.W('money'), ctx.W('faked'))
    tm, tf = ctx.W('money'), ctx.W('faked')
    cam.key(ctx.t0, (0.4, -1.4, -1.85), (0.4, 1.0, -2.0), 30); cam.key(tm - 0.45, (0.4, -1.4, -1.85), (0.4, 1.0, -2.0), 30)
    cam.key(tm + 0.2, (0.0, -6.2, 1.0), (0.0, 0.0, 1.0), 34); cam.key(tf - 0.4, (0.0, -6.0, 1.0), (0.0, 0.0, 0.9), 34); cam.key(tf + 0.1, (0.2, -3.2, -1.8), (0.5, 1.0, -2.0), 32); cam.key(ctx.t1, (0.2, -3.0, -1.85), (0.5, 1.0, -2.0), 34)
    grade(0.5, True)

# ------------------------------------------------------------------------- 13
@shot(13)
def s13(ctx):
    m = mats(); night(ctx, (-14, 70, 24), sun=1.0, sun_rot=(70, 0, -25)); cam = Cam(ctx, lens=30); graveyard_set(ctx, m, trees=False)
    ground(-20, 160, 60, m['grass'], 0.12, 80, -0.03)
    sphere((0, 4.0, 0.0), 1.2, m['soil'], scale=(1.9, 1.2, 0.5)); piv, bell = P.bell_post(m, -2.6, 4.0, 0.0, 2.4, 1.0, ctx.cam)
    S.carriage(m, 7.0, 4.0, 0.0, 1.0)
    w = Actor(ctx, 'wife', (-9.0, 3.4, 0), 2.3, tint=(0.8, 0.85, 1.0)); w.set(ctx.t0, 'dig', 'angry')
    td, tu = ctx.W('dig'), ctx.W('up'); w.move(ctx.t0, (-9.0, 3.4, 0), interp='LINEAR'); w.move(td - 0.05, (-0.9, 3.4, 0), interp='LINEAR'); w.alive(ctx.t0, ctx.t1, seed=7)
    swing(piv, ctx.t0 + 0.2, td, 10, 3, 0.3, axis=1)
    dm = mat('dirtb', (0.2, 0.11, 0.06), 1.0)
    for i in range(26):
        o = sphere((0, 0, 0), ctx.rng.uniform(.05, .11), dm, seg=8); t = td + 0.1 + (i % 13) * 0.1; x1 = ctx.rng.uniform(-2.2, 2.4)
        arc(o, t, t + 0.55, (0.1, 3.5, 0.5), (x1, 3.7 + ctx.rng.uniform(-.6, .6), 0.1), 1.3); show(o, t, t + 0.56)
    h = Actor(ctx, 'husband', (0.4, 3.9, -1.9), 2.2, tint=(0.8, 0.85, 1.0)); h.set(ctx.t0, 'up', 'grin'); h.move(ctx.t0, (0.4, 3.9, -1.9)); h.move(tu - 0.1, (0.4, 3.9, -1.9)); h.move(tu + 0.3, (0.4, 3.9, 0.35)); h.alive(tu, ctx.t1)
    sc = box((0.9, 3.85, 0.4), (0.5, 0.15, 0.36), noisy('suit', (0.2, 0.1, 0.05), (0.4, 0.25, 0.1), 12, .5, .6), bevel=0.03); show(sc, tu + 0.3)
    dots = emit('dot', (1, .9, .5), 4)
    for i in range(10):
        o = sphere((1.6 + i * 0.5, 3.4, 0.25), 0.07, dots, seg=8); show(o, ctx.W('skip') + i * 0.06 if 'skip' in [x[0] for x in ctx.words] else tu + 0.4 + i * 0.07)
    cam.key(ctx.t0, (-7.5, -3.8, 1.5), (-6, 4, 1.2), 30); cam.key(td - 0.1, (-2.0, -3.8, 1.4), (-0.5, 4, 1.1), 30); cam.key(tu + 0.1, (0.5, -3.6, 1.2), (0.4, 4, 1.0), 36)
    cam.key(ctx.t1 - 0.35, (1.5, -5.0, 1.5), (2.5, 4, 1.1), 30); cam.key(ctx.t1, (5.5, -6.0, 1.7), (6.5, 4, 1.5), 30); cam.shake(td, tu, 0.03); grade(0.5, True)

# ------------------------------------------------------------------------- 14
@shot(14)
def s14(ctx):
    m = mats(); night(ctx, (-14, 70, 24), sun=0.9, sun_rot=(65, 0, 25)); cam = Cam(ctx, lens=32)
    ground(-20, 400, 60, m['grass'], 0.12, 80, -0.03); S.carriage(m, -102.0, 4.0, 0.0, 1.0); ground(40, 400, 90, m['grass'], 0.12, 90, -0.03)
    tx = ctx.t0 + 0.4; xb = [box((-98.0, 1.0, 2.4), (3.6, 0.18, 0.3), emit('xr', (0.9, 0.1, 0.1), 3), rot=(0, math.radians(a), 0), bevel=0.02) for a in (38, -38)]
    for o in xb: show(o, tx, ctx.W('instead') - 0.02); o.scale = (0.2, 1, 0.2); o.keyframe_insert('scale', frame=F(tx)); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=F(tx) + 5)
    c, fl, g, l = wife_room(ctx, m)
    w = Actor(ctx, 'wife', (0.9, 3.45, 0.3), 1.95, tint=(0.7, 0.75, 1.0), rim=(.5, .6, 1.0), shadow=False); w.set(ctx.t0, 'down', 'worry'); w.alive(ctx.t0, ctx.t1)
    cam.key(ctx.t0, (-101.0, -7.5, 1.8), (-100.5, 4, 1.7), 30); cam.key(ctx.W('instead') - 0.02, (-100.5, -7.4, 1.8), (-100.3, 4, 1.7), 30)
    cb = Cam(ctx, 'roomcam', 28); cb.key(ctx.W('instead'), (0.0, 0.2, 1.6), (0.0, 4.5, 1.25), 30); cb.key(ctx.t1, (0.0, 1.5, 1.55), (0.1, 4.5, 1.25), 32); cut(ctx, cb, ctx.W('instead')); grade(0.55, True)

# ------------------------------------------------------------------------- 15
@shot(15)
def s15(ctx):
    m = mats(); cam = Cam(ctx, lens=28); sky(ctx, (0.05, 0.06, 0.14), (0.02, 0.025, 0.07), 1.0, 1.0)
    c, fl, g, l = wife_room(ctx, m)
    moon_o = sphere((5.5, 11, 4.2), 0.9, emit('moon', (0.85, 0.9, 1.0), 4)); glow_card((5.5, 10.5, 4.2), 5, (0.55, 0.65, 1.0), 1.0, 'mh', ctx.cam)
    for tt, p in ((ctx.t0, (5.5, 11, 4.2)), (ctx.t1, (-1.6, 11, 1.0))): kf(moon_o, 'location', tt, p, interp='LINEAR')
    w = Actor(ctx, 'wife', (0.9, 3.45, 0.3), 1.95, tint=(0.7, 0.75, 1.0), rim=(.5, .6, 1.0), shadow=False); w.set(ctx.t0, 'down', 'worry'); w.set(ctx.t0 + (ctx.t1 - ctx.t0) * 0.5, 'hold', 'worry'); w.alive(ctx.t0, ctx.t1)
    for tt, sz in ((ctx.t0, 1.0), (ctx.t1, 0.3)): kf(c, 'scale', tt, (1, 1, sz), interp='LINEAR'); 
    for o, dz in ((fl, 0.0),):
        for tt, sz in ((ctx.t0, 0.0), (ctx.t1, -0.1)): kf(o, 'location', tt, (o.location.x, o.location.y, o.location.z + sz), interp='LINEAR')
    dm = emit('rdot', (1, .8, .3), 5); t0, t1 = ctx.t0, ctx.t1
    times = [43.28 + k * 0.13 for k in range(6)] + [44.25, 44.62, 45.05, 45.62]
    for tt in times:
        u = (tt - t0) / (t1 - t0); o = sphere((0, 0, 0), 0.03, dm, seg=10); o.parent = ctx.cam; o.location = (-0.95 + 1.9 * u, -1.35, -2.2); show(o, tt)
        o.scale = (2.2, 2.2, 2.2); o.keyframe_insert('scale', frame=F(tt)); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=F(tt) + 4)
    plane((0, 0, 0), 1, 1, emit('strip', (0.3, 0.3, 0.4), 0.2), rot=(0, 0, 0)).hide_render = True
    cam.key(t0, (0.0, 0.3, 1.55), (0.0, 4.5, 1.3), 30); cam.key(t1, (0.0, 1.6, 1.5), (0.1, 4.5, 1.25), 32); grade(0.6, True)

# ------------------------------------------------------------------------- 16
@shot(16)
def s16(ctx):
    m = mats(); cam = Cam(ctx, lens=28); sky(ctx, (1.0, 0.55, 0.28), (0.22, 0.32, 0.62), 0.0, 1.0)
    light('SUN', (0, 0, 20), (1, .7, .45), 2.6, 0.06, rot=(math.radians(82), 0, math.radians(-10)), name='dawn'); graveyard_set(ctx, m, dusk=True)
    ground(-20, 160, 60, m['grass'], 0.12, 80, -0.03)
    sun = sphere((0, 78, 2), 4.5, emit('sun', (1, .82, .5), 8)); glow_card((0, 76, 4), 70, (1, .6, .3), 1.6, 'sg', ctx.cam, 1.2)
    for tt, z in ((ctx.t0, -1.0), (ctx.W('sunrise') + 0.1, 3.0), (ctx.t1, 9.0)): kf(sun, 'location', tt, (0, 78, z), interp='BEZIER')
    piv, bell = P.bell_post(m, -0.4, 6.0, 0.0, 2.6, 1.8, ctx.cam); glow_card((0.9, 5.8, 3.7), 3.5, (1, .7, .3), 0.8, 'bg', ctx.cam)
    swing(piv, ctx.t0, ctx.W('stops') + 0.2, 14, 0, 0.9, axis=1)
    for i in range(7):
        b = box((0, 0, 0), (0.5, 0.02, 0.08), mat('bird', (0.02, 0.02, 0.03), 1), rot=(0, 0, 0)); x0 = ctx.rng.uniform(-6, 4); y = ctx.rng.uniform(30, 50); z0 = ctx.rng.uniform(8, 14)
        for k in range(12):
            tt = ctx.t0 + k * (ctx.t1 - ctx.t0) / 11; b.location = (x0 + k * 1.2, y, z0 + math.sin(k + i) * 0.6); b.rotation_euler[1] = math.radians(25 if k % 2 else -25); b.keyframe_insert('location', frame=F(tt)); b.keyframe_insert('rotation_euler', index=1, frame=F(tt))
    cam.key(ctx.t0, (1.4, -1.4, 1.2), (0.3, 6, 2.4), 28); cam.key(ctx.W('sunrise') - 0.2, (1.4, -1.4, 1.2), (0.3, 6, 2.4), 28); cam.key(ctx.W('sunrise') + 0.6, (0.9, -1.6, 1.4), (0.0, 78, 6.0), 30); cam.key(ctx.t1, (0.8, -1.6, 1.4), (0.0, 78, 6.6), 30)
    grade(0.45, True, glare_thr=0.7)

# ------------------------------------------------------------------------- 17
@shot(17)
def s17(ctx):
    m = mats(); cam = Cam(ctx, lens=28); sky(ctx, (1.0, 0.6, 0.35), (0.25, 0.35, 0.65), 0.0, 1.0)
    light('SUN', (0, 0, 20), (1, .72, .5), 3.0, 0.06, rot=(math.radians(60), 0, math.radians(-25)), name='morning')
    gm = noisy('gday', (0.06, 0.18, 0.08), (0.2, 0.34, 0.12), 2.5, 0.4, 0.9); ground(30, 160, 120, gm, 0.05, 80, -0.02); hills(60, (0.4, 0.3, 0.4), 3, 6, 1)
    for bx, by, sx, sy in ((-1.9, 2.0, 1.2, 4), (1.9, 2.0, 1.2, 4), (0, 3.3, 2.7, 1.4), (0, 0.7, 2.7, 1.4)): box((bx, by, -0.5), (sx, sy, 1.0), m['soil'], bevel=0.04)
    box((0, 2.0, -1.2), (2.4, 1.6, 0.1), m['coffin']); box((0, 2.0, -1.0), (2.2, 1.4, 0.1), mat('cof', (0.2, 0.03, 0.05), 0.9))
    mound = sphere((0, 2.0, -0.4), 1.0, m['soil'], scale=(1.3, 0.8, 0.4)); mound.scale = (0.01, 0.01, 0.01); mound.keyframe_insert('scale', frame=F(ctx.t0))
    tb = ctx.W('buried'); mound.keyframe_insert('scale', frame=F(tb)); mound.scale = (1.5, 1.0, 0.5); mound.keyframe_insert('scale', frame=F(tb) + 20); mound.location = (0, 2.0, -0.1)
    P.sticks_to_papers(ctx, 16, (-1.0, 1.0, 1.5, 2.5), 3.2, -0.8, ctx.t0 + 0.2, tb)
    for x, y, k in ((-3.4, 0.6, 'f1'), (-1.9, -0.7, 'f2'), (1.9, -0.7, 'f3'), (3.4, 0.6, 'f4')):
        a = Actor(ctx, k, (x, y, 0), 2.1, tint=(1.0, 0.9, 0.8), rim=(1, .7, .4)); a.set(ctx.t0, 'up', 'angry'); a.set(tb, 'hold', 'worry'); a.alive(ctx.t0, ctx.t1, seed=int(x * 5))
    cam.key(ctx.t0, (0.0, -4.4, 3.4), (0.0, 2.0, 0.2), 30); cam.key(ctx.t1, (0.0, -3.4, 2.8), (0.0, 2.0, 0.3), 32); grade(0.45, True)

# ------------------------------------------------------------------------- 18
@shot(18)
def s18(ctx):
    m = mats(); cam = Cam(ctx, lens=30); sky(ctx, (1.0, 0.78, 0.5), (0.35, 0.52, 0.85), 0.0, 1.0)
    light('SUN', (0, 0, 20), (1, .82, .58), 3.2, 0.06, rot=(math.radians(62), 0, math.radians(-22)), name='morning')
    gm = noisy('gday', (0.08, 0.24, 0.08), (0.24, 0.42, 0.14), 2.5, 0.4, 0.9); ground(30, 200, 120, gm, 0.1, 90, -0.02)
    hills(60, (0.45, 0.55, 0.42), 2, 7, 1); hills(85, (0.55, 0.65, 0.58), 4, 9, 2)
    P.house(m, 0, 10, 8.0, 4.5, 3.8, (0.55, 0.42, 0.28), (0.3, 0.12, 0.1), lit=(), cam=ctx.cam, seed=9)
    for i in range(34): sphere((ctx.rng.uniform(-4.2, 4.2), 6.8 + ctx.rng.uniform(-0.2, 0.3), 0.18), 0.1, mat('fl', ctx.rng.choice([(0.9, 0.1, 0.15), (0.95, 0.75, 0.1), (0.9, 0.9, 0.9)]), 0.7), seg=8)
    sm = glow_mat('smoke', (0.9, 0.9, 0.92), 0.8, 0.9)
    for i in range(9):
        o = glow_card((2.1, 10.3, 5.2), 1.2, (0.9, 0.9, 0.92), 0.8, 'smoke', ctx.cam, 0.9); t = ctx.t0 + i * 0.18
        for k, (dz, sz) in enumerate(((0, 0.6), (0.9, 1.1), (1.8, 1.8))): o.location = (2.1 + 0.2 * k * (1 + i % 2), 10.3, 5.2 + dz); o.scale = (sz, sz, sz); o.keyframe_insert('location', frame=F(t + k * 0.5)); o.keyframe_insert('scale', frame=F(t + k * 0.5))
        show(o, t, t + 1.1)
    w = Actor(ctx, 'wife', (0.1, 7.1, 0.24), 2.1, tint=(1.0, 0.95, 0.85), rim=(1, .85, .5)); w.set(ctx.t0, 'chest', 'smirk'); w.alive(ctx.t0, ctx.t1)
    card(ctx, 'deed', (0.65, 6.8, 1.25), 0.62, 0.76, rot=(math.radians(90), math.radians(-8), 0))
    cam.key(ctx.t0, (0.7, 0.6, 1.3), (0.1, 7.0, 1.3), 34); cam.key(ctx.t1, (0.3, -4.6, 2.3), (0.1, 8.5, 2.2), 28); grade(0.4, True, glare_thr=0.8)
