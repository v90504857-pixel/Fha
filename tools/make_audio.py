"""Sound effects + background music (synthesised in Python) mixed under the voice-over -> build/mix.wav
BGM:  drop a royalty-free track into assets/music/ (mp3/wav/ogg) to use it instead of the built-in score.
Levels (edit below): BGM_LEVEL = background music vs the voice (0.35 = 35%), SFX_LEVEL = sound effects (kept quiet)."""
import os, sys, json, glob, subprocess, wave
import numpy as np
ROOT = os.path.join(os.path.dirname(__file__), '..'); SR = 44100
BGM_LEVEL = float(os.environ.get('BGM_LEVEL', 0.35)); SFX_LEVEL = float(os.environ.get('SFX_LEVEL', 0.26)); DUCK = 0.22
words = json.load(open(os.path.join(ROOT, 'data', 'words.json'))); TL = json.load(open(os.path.join(ROOT, 'data', 'timeline.json')))
DUR = TL['duration']; N = int((DUR + 1.0) * SR); rng = np.random.default_rng(11)

def W(word, nth=0, after=0.0):
    return [w for w in words if w[0] == word and w[1] >= after - 1e-6][nth][1]
def T0(n): return TL['shots'][n - 1]['t0']
def T1(n): return TL['shots'][n - 1]['t1']

def add(buf, t, x, g=1.0):
    i = int(t * SR); 
    if i < 0 or i >= len(buf): return
    j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i] * g
def env_exp(n, tau): return np.exp(-np.arange(n) / SR / tau)
def noise(n): return rng.standard_normal(n)
def lp(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k; return np.concatenate([y, np.zeros(k - 1)])
def bp(x, lo, hi): return lp(x, max(1, int(SR / hi))) - lp(x, max(2, int(SR / lo)))

def bell(f0=640, dur=2.2, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for r, a, d in ((1, 1, 1.0), (2.0, .55, .7), (2.76, .6, .55), (4.07, .35, .35), (5.4, .3, .25), (8.93, .12, .12)):
        y += a * np.sin(2 * np.pi * f0 * r * t + 0.3 * r) * np.exp(-t / (d * dur * 0.45))
    y *= np.minimum(1, t / 0.004); return y / np.max(np.abs(y)) * 0.55 * vel
def thud(vel=1.0, dur=0.45, f=70):
    n = int(dur * SR); t = np.arange(n) / SR; fr = f * (1 + 1.2 * np.exp(-t / 0.05)); y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.12) + 0.25 * lp(noise(n), 30) * np.exp(-t / 0.03)
    return y / np.max(np.abs(y)) * 0.6 * vel
def whoosh(dur=0.45, vel=1.0, f0=400, f1=2500):
    n = int(dur * SR); t = np.linspace(0, 1, n); x = noise(n); y = np.zeros(n)
    for a, b in ((0, .5), (.5, 1)): 
        pass
    y = bp(x, f0, f1) * np.sin(np.pi * t) ** 1.6; return y / (np.max(np.abs(y)) + 1e-9) * 0.5 * vel
def burst(dur=0.2, vel=1.0, lo=300, hi=4000, tau=0.06):
    n = int(dur * SR); y = bp(noise(n), lo, hi) * env_exp(n, tau); return y / (np.max(np.abs(y)) + 1e-9) * 0.5 * vel
def tick(vel=1.0):
    n = int(0.08 * SR); y = np.sin(2 * np.pi * 1900 * np.arange(n) / SR) * env_exp(n, 0.008) + 0.4 * noise(n) * env_exp(n, 0.004); return y / np.max(np.abs(y)) * 0.35 * vel
def chirp(vel=1.0):
    n = int(0.16 * SR); t = np.arange(n) / SR; f = 3200 + 1800 * np.sin(np.pi * t / 0.16) + 300 * np.sin(2 * np.pi * 30 * t); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.16) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 45 * t)); return y * 0.3 * vel
def wind(dur, vel=1.0, seed=0):
    n = int(dur * SR); r = np.random.default_rng(seed); x = r.standard_normal(n); y = bp(x, 120, 900); t = np.arange(n) / SR
    g = 0.5 + 0.5 * np.sin(2 * np.pi * t / 5.3 + seed) * np.sin(2 * np.pi * t / 2.1 + 1); return y / (np.max(np.abs(y)) + 1e-9) * g * 0.5 * vel
def heart(vel=1.0): 
    a = thud(vel, 0.3, 55); b = np.zeros(int(0.5 * SR)); b[:len(a)] += a; c = thud(vel * 0.7, 0.3, 48); b[int(0.2 * SR):int(0.2 * SR) + len(c)] += c[:len(b) - int(0.2 * SR)]; return b
def scratch(dur=0.28, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = 1800 * np.exp(-t / 0.08); y = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * noise(n)) * np.exp(-t / 0.2); return y / np.max(np.abs(y)) * 0.4 * vel
def musicbox(f, vel=1.0, dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR; y = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t / 0.45); return y / np.max(np.abs(y)) * 0.35 * vel

# ------------------------------------------------------------------ sound effects
def sfx():
    b = np.zeros(N); w = lambda *a, **k: W(*a, **k)
    add(b, 0, wind(DUR + 1, 0.35, 1), 0.7)                                                       # night wind under everything
    for n in range(2, 19): add(b, T0(n) - 0.05, whoosh(0.3, 0.35, 300, 1800), 1.0)               # soft cut whoosh
    # 1  grave bell
    t0 = T0(1); add(b, w('bell', 0, t0), bell(620, 1.8, 0.45)); add(b, w('finger', 0, t0), bell(700, 1.2, 0.3))
    # 2  nightmare: heartbeat
    t = w('scared', 0, T0(2)) - 0.3
    while t < T1(2): add(b, t, heart(0.6)); t += 0.78
    # 3  row of bells
    t0 = T0(3); add(b, w('bell', 0, t0 + 1.0), bell(560, 1.6, 0.4)); add(b, w('top', 0, t0), bell(620, 1.4, 0.35)); add(b, w('string', 0, t0), bell(700, 1.6, 0.4))
    # 4  bell clangs, growing
    t0 = T0(4); t = w('bell', 0, t0); k = 0
    while t < T1(4): add(b, t, bell(480 + 8 * (k % 3), 2.2, 0.4 + min(0.6, k * 0.12))); t += 0.5; k += 1
    add(b, w('two', 0, t0), thud(0.5, 0.5, 60)); add(b, w('two', 0, t0) + 0.02, tick(0.9))
    # 5  neighbour: tiny far bell, then faster
    t0 = T0(5); r = w('rings', 0, t0); f = w('faster', 0, t0)
    for tt, v in ((r, .22), (r + .6, .22), (f, .3), (f + .25, .34), (f + .5, .4)): add(b, tt, bell(1100, 0.9, v))
    add(b, f - 0.05, whoosh(0.6, 0.5, 200, 1500))
    # 6  street argument whips
    t0 = T0(6); y0, n0 = w('you', 0, t0), w('no', 0, t0)
    for tt in (y0 - 0.2, n0 - 0.14, T1(6) - 0.5): add(b, tt, whoosh(0.22, 0.6, 500, 3500))
    # 7  dragging
    t = T0(7) + 0.1
    while t < T1(7): add(b, t, burst(0.16, 0.45, 200, 1500, 0.05)); t += 0.34
    # 8  stamp
    s = w('signed', 0, T0(8)); add(b, s, thud(1.0, 0.5, 80)); add(b, s + 0.01, burst(0.12, 0.8, 1500, 7000, 0.03))
    # 9  through the window, shovel clink
    t0 = T0(9); d = w('dark', 0, t0); add(b, d - 0.55, whoosh(0.9, 0.5, 150, 1200)); add(b, w('shovel', 0, t0), tick(1.2)); add(b, w('shovel', 0, t0) + 0.04, bell(2200, 0.35, 0.12))
    # 10 three short, one long
    for i, (tt, dur) in enumerate(((29.30, .12), (29.55, .12), (29.80, .12), (30.14, .8))):
        add(b, tt, bell(560, 1.0 if dur < 0.3 else 3.0, 0.9)); add(b, tt, thud(0.45, 0.2, 90))
    t = T0(10)
    while t < T1(10): add(b, t, heart(0.5)); t += 0.9
    # 11 flashback jingles + record scratch
    t0 = T0(11)
    for k in range(3): add(b, t0 + 0.45 + k * 0.5, bell(1300, 0.7, 0.3)); 
    wt = w('wait', 0, t0); add(b, wt, scratch(0.3, 0.8)); add(b, wt + 0.05, thud(0.6, 0.3, 70))
    # 12 creditors, papers
    t0 = T0(12); add(b, w('money', 0, t0), burst(0.5, 0.35, 2000, 6000, 0.25))
    for tt in (w('money', 0, t0) + 0.2, w('faked', 0, t0) - 0.4): add(b, tt, whoosh(0.5, 0.4, 150, 900))
    # 13 the plan: run, dig, dirt
    t0 = T0(13); td = w('dig', 0, t0); t = t0 + 0.1
    while t < td - 0.1: add(b, t, thud(0.25, 0.12, 120)); t += 0.22
    add(b, t0 + 0.2, bell(520, 1.4, 0.5)); t = td + 0.05
    while t < w('up', 0, t0): add(b, t, burst(0.15, 0.5, 300, 2500, 0.05)); add(b, t + 0.1, thud(0.35, 0.2, 100)); t += 0.2
    add(b, w('up', 0, t0) + 0.2, thud(0.5, 0.3, 90)); add(b, T1(13) - 0.4, whoosh(0.45, 0.5, 300, 2500))
    # 14 red X
    tx = T0(14) + 0.4; add(b, tx, thud(1.0, 0.8, 50)); add(b, tx, scratch(0.18, 0.4))
    # 15 clock + bell rhythm fading
    t = T0(15)
    while t < T1(15): add(b, t, tick(0.5)); t += 1.0
    for tt, v in zip([43.28 + k * 0.13 for k in range(6)] + [44.25, 44.62, 45.05, 45.62], [.35, .35, .35, .4, .4, .4, .3, .26, .2, .15]): add(b, tt, bell(520, 1.3, v))
    # 16 slowing rings, birds, sunrise
    t0 = T0(16); stop = w('stops', 0, t0); t = t0; gap = 0.5; v = 0.7
    while t < stop: add(b, t, bell(500, 1.8, v)); t += gap; gap *= 1.35; v *= 0.8
    for k in range(6): add(b, w('sunrise', 0, t0) + 0.2 + k * 0.28 + 0.1 * (k % 2), chirp(0.7))
    # 17 IOUs fall, dirt covers
    t0 = T0(17); t = t0 + 0.2
    while t < w('buried', 0, t0): add(b, t, burst(0.18, 0.3, 2500, 7000, 0.07)); t += 0.23
    add(b, w('buried', 0, t0), thud(0.7, 0.6, 60)); add(b, w('buried', 0, t0), burst(0.5, 0.5, 200, 1800, 0.2))
    # 18 morning, music-box tag
    t0 = T0(18)
    for k in range(5): add(b, t0 + 0.1 + k * 0.3 + 0.1 * (k % 2), chirp(0.6))
    for k, f in enumerate((659, 784, 988, 784, 1319)): add(b, t0 + 0.2 + k * 0.28, musicbox(f, 0.55))
    return b

# ------------------------------------------------------------------ built-in score
def midi(n): return 440 * 2 ** ((n - 69) / 12)
def pad(f, dur, vel=1.0, att=1.2):
    n = int(dur * SR); t = np.arange(n) / SR; y = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.0007 * s)) / k for k in (1, 2, 3) for s in (-1, 1))
    e = np.minimum(1, t / att) * np.minimum(1, (dur - t) / (att * 1.2)); return y * e * vel * 0.12
def pluck(f, vel=1.0, dur=1.4):
    n = int(dur * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t / 0.5) * vel * 0.2
def score():
    b = np.zeros(N); chords = [(45, 52, 57, 60), (41, 48, 53, 57), (38, 45, 50, 53), (40, 47, 52, 56)]      # Am F Dm E
    bar = 4.0; t = 0.0; i = 0; end_t = T0(16)
    while t < DUR + 1:
        ch = chords[i % 4] if t < T0(17) - 0.01 else (48, 55, 60, 64)                                              # last two shots resolve to C major
        for nt in ch: add(b, t, pad(midi(nt), bar + 1.0, 0.8 if nt < 50 else 0.6))
        for k, nt in enumerate((ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 12, ch[3] + 12, ch[1] + 24, ch[3] + 12, ch[2] + 12)):
            if rng.random() < 0.8: add(b, t + k * bar / 8, pluck(midi(nt), 0.7 if k % 2 else 1.0))
        t += bar; i += 1
    # tension pulse during the knocking/waiting shots
    tt = T0(10)
    while tt < T0(16):
        add(b, tt, pad(midi(33), 0.9, 1.0, 0.1) * (1.0 + 0.6 * (tt - T0(10)) / (T0(16) - T0(10)))); tt += 1.0
    return b

def decode(path, mono=True):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']); return np.frombuffer(raw, np.float32).copy()

def main():
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
    vo = decode(os.path.join(ROOT, 'assets', 'voice.mp3')); n = N; v = np.zeros(n); v[:len(vo)] = vo[:n]
    vrms = np.sqrt(np.mean(vo[np.abs(vo) > 0.02] ** 2) + 1e-9)
    ext = sorted(sum([glob.glob(os.path.join(ROOT, 'assets', 'music', '*.' + e)) for e in ('mp3', 'wav', 'ogg', 'm4a', 'flac')], []))
    if ext:
        m = decode(ext[0]); reps = int(np.ceil(n / len(m))); m = np.tile(m, reps)[:n]; print('BGM from', os.path.basename(ext[0]))
    else: m = score(); print('BGM: built-in score')
    fade = np.minimum(1, np.arange(n) / SR / 1.5) * np.minimum(1, (n - np.arange(n)) / SR / 2.5); m = m * fade
    m *= (vrms * BGM_LEVEL) / (np.sqrt(np.mean(m ** 2)) + 1e-9)
    env = np.abs(v); k = int(0.25 * SR); env = lp(env, k); duck = 1 - DUCK * np.clip(env / (np.percentile(env, 90) + 1e-9), 0, 1); m *= duck
    s = sfx(); s *= (vrms * SFX_LEVEL * 3.0) / (np.max(np.abs(s)) + 1e-9) * 0.4 if False else 1.0; s *= SFX_LEVEL * (vrms / 0.12)
    mix = v + m + s; mix = np.tanh(mix * 1.1) / 1.1
    pk = np.max(np.abs(mix)); mix = mix / pk * 0.89 if pk > 0.89 else mix
    mix = mix[:int((DUR + 0.5) * SR)]; out = os.path.join(ROOT, 'build', 'mix.wav')
    with wave.open(out, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); st = np.repeat(mix[:, None], 2, 1); f.writeframes((st * 32767).astype('<i2').tobytes())
    print('mix.wav  peak %.2f  voice_rms %.3f  bgm_rms %.3f  sfx_peak %.3f' % (np.max(np.abs(mix)), vrms, np.sqrt(np.mean(m ** 2)), np.max(np.abs(s))))
if __name__ == '__main__': main()
