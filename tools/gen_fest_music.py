# Two original tracks for the college fest, played by numpy: "Tarang" (DJ night, 128 BPM, dhol and tumbi over synths) and "Dhoop" (band night, 92 BPM).
# Also writes data/fest.json with the beat grid, the parts of each song and the lead notes, so that lights, crowd and the rhythm game follow the music.
# python3 tools/gen_fest_music.py   (needs numpy, scipy, ffmpeg)
import numpy as np, json, subprocess, os
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR = 44100
R = np.random.default_rng(21)
HERE = os.path.dirname(os.path.abspath(__file__)) + '/..'
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR
noise = lambda d: R.uniform(-1, 1, int(d * SR))


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, np.clip(np.asarray(f, float) / (SR / 2), 1e-4, .98), kind, output='sos'), x)


class Mix:
    def __init__(s, sec):
        s.n = int(sec * SR) + SR * 4
        s.b = {k: np.zeros((2, s.n)) for k in ('dry', 'duck', 'wet', 'duckwet')}

    def add(s, x, t, v=1., pan=0., bus='dry'):
        i = int(round(t * SR))
        if i < 0 or i >= s.n:
            return
        x = np.atleast_2d(x)
        if x.shape[0] == 1:
            a = (pan + 1) * np.pi / 4
            x = np.vstack([x[0] * np.cos(a), x[0] * np.sin(a)]) * 1.15
        m = min(x.shape[1], s.n - i)
        s.b[bus][:, i:i + m] += x[:, :m] * v

    def out(s, duck, rev=1.9, wet=.28):
        n = int(rev * 1.6 * SR)
        e = np.exp(-np.arange(n) / SR * 6.9 / rev)
        ir = np.vstack([filt(filt(R.normal(0, 1, n), 'low', 6500), 'high', 220) * e for _ in range(2)])
        ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
        d = s.b['duck'] * duck[: s.n] + s.b['dry']
        w = s.b['wet'] + s.b['duckwet'] * duck[: s.n]
        W = np.vstack([fftconvolve(w[c], ir[c])[: s.n] for c in (0, 1)])
        return d + w * .55 + W * wet


# ---- drums
def kick(v=1.):
    t = T(.42)
    p = 2 * np.pi * np.cumsum(47 + 150 * np.exp(-t * 36)) / SR
    return np.tanh((np.sin(p) * np.exp(-t * 7.2) + filt(noise(.42), 'high', 2500) * np.exp(-t * 260) * .35) * 1.5) * v


def clap():
    t = T(.34)
    e = sum(np.exp(-np.maximum(0, t - d) * 170) * (t >= d) for d in (0, .011, .023)) * .7 + np.exp(-t * 17) * .5
    return filt(noise(.34), 'band', [900, 5200]) * e


def snare():
    t = T(.32)
    return (np.sin(2 * np.pi * (185 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 20) * .7 + filt(noise(.32), 'band', [1200, 9000]) * np.exp(-t * 15) * .8)


def hat(o=False):
    t = T(.3 if o else .07)
    return filt(noise(.3 if o else .07), 'high', 7600) * np.exp(-t * (13 if o else 62))


def crash(d=2.6):
    t = T(d)
    return filt(noise(d), 'high', 3800) * np.exp(-t * 1.9)


def dhol(big):
    if big:
        t = T(.5)
        p = 2 * np.pi * np.cumsum(66 + 46 * np.exp(-((t - .05) / .06) ** 2) + 40 * np.exp(-t * 60)) / SR
        return np.tanh(np.sin(p) * np.exp(-t * 7) * 1.6 + filt(noise(.5), 'low', 420) * np.exp(-t * 45) * .8)
    t = T(.16)
    return np.sin(2 * np.pi * (345 - 90 * t) * t) * np.exp(-t * 34) * .6 + filt(noise(.16), 'band', [1100, 4200]) * np.exp(-t * 52) * .8


# ---- strings and synths
def pluck(f, d, bright=.6, g=.996, seed=None):
    n = int(d * SR)
    P = SR / f
    p = int(P - .25)
    fr = P - p
    r = np.random.default_rng(seed) if seed is not None else R
    x = np.zeros(n)
    b = r.uniform(-1, 1, p)
    x[:p] = lfilter([bright], [1, -(1 - bright)], b)[: min(p, n)]
    a = np.zeros(p + 2)
    a[0] = 1
    a[p] = -g * (1 - fr) if fr < 1 else 0
    a[p + 1] = -g * fr if fr < 1 else -g
    y = lfilter([1], a, x)
    k = min(n, int(.02 * SR))
    y[-k:] *= np.linspace(1, 0, k)
    return y


def saws(f, d, cut=6000, a=.004, r=.08, n=7, det=.011, res=None):
    t = T(d)
    L = np.zeros((2, len(t)))
    for i in range(n):
        q = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        ph = R.random()
        s = 2 * ((t * f * (1 + det * q) + ph) % 1) - 1
        L[0] += s * (.5 - q * .35)
        L[1] += s * (.5 + q * .35)
    L /= n ** .6
    e = np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (d - t) / r))
    return np.vstack([filt(filt(c, 'low', cut), 'low', cut * 1.4) for c in L]) * e


def sub(f, d):
    t = T(d)
    s = np.sin(2 * np.pi * f * t) * .9 + filt(2 * ((t * f) % 1) - 1, 'low', 420) * .5
    return np.tanh(s * 1.3) * np.minimum(1, t / .006) * np.minimum(1, np.maximum(0, (d - t) / .03))


def flute(notes, spb):
    """notes: [(beat, midi, beats)]; glides from note to note like a bansuri"""
    end = max(b + l for b, _, l in notes) * spb + .4
    t = T(end)
    f = np.zeros(len(t))
    e = np.zeros(len(t))
    for i, (b, m, l) in enumerate(notes):
        a, z = int(b * spb * SR), int((b + l) * spb * SR)
        f[a:] = mid(m)
        z = min(z, len(t))
        k = z - a
        u = np.arange(k) / SR
        e[a:z] = np.minimum(1, u / .06) * np.minimum(1, (k / SR - u) / .07) * (.8 + .2 * np.minimum(1, u / .5))
    f = lfilter([1 - .9988], [1, -.9988], f - f[0]) + f[0]
    e = filt(e, 'low', 30)
    vib = 1 + .006 * np.sin(2 * np.pi * 5.3 * t) * np.clip(filt(e, 'low', 2), 0, 1)
    p = 2 * np.pi * np.cumsum(f * vib) / SR
    air = filt(noise(end)[: len(t)], 'band', [1500, 5000]) * .10
    return (np.sin(p) + .32 * np.sin(2 * p) + .12 * np.sin(3 * p) + air) * e


def lead_guitar(notes, spb, drive=9):
    end = max(b + l for b, _, l in notes) * spb + 1.2
    y = np.zeros(int(end * SR))
    for b, m, l in notes:
        s = pluck(mid(m), l * spb + .25, .75, .9985)
        i = int(b * spb * SR)
        y[i:i + len(s)] += s[: len(y) - i]
    y = np.tanh(filt(y, 'high', 200) * drive)
    return filt(filt(y, 'low', 4200), 'high', 160)


def master(x, name, target=None):
    x = filt(x, 'high', 28)
    x = np.tanh(x / np.percentile(np.abs(x), 99.8) * 1.1)
    raw = (x.T / np.abs(x).max() * .56 * 32000).astype('<i2').tobytes()
    out = f'{HERE}/music/{name}.mp3'
    os.makedirs(HERE + '/music', exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-ar', str(SR), '-c:a', 'libmp3lame', '-q:a', '5', out], input=raw, check=True)
    print(name, round(x.shape[1] / SR, 1), 's', os.path.getsize(out) // 1024, 'KB')


# ================================================================ "Tarang": the DJ night
def tarang():
    bpm, spb = 128, 60 / 128
    bar = spb * 4
    st = spb / 4
    PARTS = [('intro', 0), ('verse', 8), ('build', 16), ('drop', 24), ('break', 40), ('build', 48), ('drop', 56), ('outro', 72), ('end', 76)]
    part = lambda b: [n for n, s in PARTS if s <= b][-1]
    M = Mix(76 * bar + 1)
    CH = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])]
    HOOK = [[(0, 76), (3, 74), (6, 72), (8, 74), (11, 72), (14, 69)], [(0, 72), (3, 69), (6, 67), (8, 69), (14, 67), (15, 69)], [(0, 76), (3, 74), (6, 72), (8, 76), (11, 79), (14, 76)], [(0, 74), (3, 71), (6, 74), (8, 76), (10, 74), (12, 72), (14, 71)]]
    TUMBI = [(0, 81), (2, 81), (3, 84), (4, 81), (6, 79), (7, 81), (8, 76), (10, 79), (11, 81), (12, 79), (14, 76), (15, 74)]
    K, C, H, O, DB, DN, SN = kick(), clap(), hat(), hat(True), dhol(True), dhol(False), snare()
    tum = {m: np.tanh(pluck(mid(m), .3, .95, .985, m) * 3) for _, m in TUMBI}
    lead, duckt = [], []
    for b in range(76):
        t0, p, c = b * bar, part(b), CH[b % 4]
        beat = lambda q: t0 + q * spb
        four = p == 'drop' or (p == 'intro' and b >= 4) or p == 'verse' or p == 'outro' and b < 75 or (p == 'build' and b % 8 < 6)
        if four:
            for q in range(4):
                M.add(K, beat(q), .8 if p == 'drop' else .62)
                duckt.append(beat(q))
        # dhol, chaal rhythm with a light swing
        if p in ('verse', 'drop', 'outro') or p == 'intro' and b >= 6:
            for i in range(8):
                t = t0 + (i // 2) * spb + (.56 * spb if i % 2 else 0)
                v = .5 if p == 'drop' else .6
                if i in (0, 5, 6):
                    M.add(DB, t, v * .8, -.1)
                if i != 0:
                    M.add(DN, t, v * (.55 if i in (2, 7) else .4), .25, 'dry')
                    M.add(DN, t, v * .12, .25, 'wet')
        if p in ('drop', 'verse', 'outro'):
            for q in (1, 3):
                M.add(C, beat(q), .5 if p == 'drop' else .34, 0, 'dry')
                M.add(C, beat(q), .22, 0, 'wet')
            for i in range(16):
                M.add(H, t0 + i * st, .16 if i % 4 else .08, .3 * (-1) ** i)
            for q in range(4):
                M.add(O, beat(q + .5), .2 if p == 'drop' else .1)
        # arpeggio in intro, build and break
        if p in ('intro', 'build', 'break', 'verse'):
            for i in range(16):
                n = c[1][[0, 2, 1, 3, 2, 1, 3, 2][i % 8]] + 12
                M.add(pluck(mid(n), .42, .5, .99, n), t0 + i * st, {'intro': .26, 'build': .36, 'break': .16, 'verse': .2}[p] * (1.2 if i % 4 == 0 else 1), .5 * np.sin(i * 1.3), 'duckwet')
        # tumbi riff
        if p == 'verse' or p == 'drop' and b >= 64 or p == 'intro' and b >= 6:
            for i, m in TUMBI:
                M.add(tum[m], t0 + i * st, .5 if p == 'verse' else .34, .15)
                M.add(tum[m], t0 + i * st, .12, -.3, 'wet')
        # bass
        if p == 'verse':
            for i in (0, 3, 6, 10, 13):
                M.add(sub(mid(c[0] - 12), st * 2.4), t0 + i * st, .34, 0, 'duck')
        if p == 'drop':
            for i in range(8):
                M.add(sub(mid(c[0] - 12), spb * .44), t0 + (i * .5) * spb, .46, 0, 'duck')
            for n in c[1]:
                M.add(saws(mid(n), bar, 5200, .005, .1), t0, .2, 0, 'duck')
                M.add(saws(mid(n + 12), bar, 6500, .005, .1), t0, .11, 0, 'duckwet')
            for j, (i, m) in enumerate(HOOK[b % 4]):
                nx = HOOK[b % 4][j + 1][0] if j + 1 < len(HOOK[b % 4]) else 16
                d = (nx - i) * st * .92
                M.add(saws(mid(m), d, 9000, .003, .05, 5, .008), t0 + i * st, .66, 0, 'duck')
                M.add(saws(mid(m + 12), d, 9500, .003, .05, 3, .006), t0 + i * st, .24, 0, 'duckwet')
                lead.append([round(t0 + i * st, 3), m, round(d, 3)])
        if p in ('break', 'intro') or p == 'build':
            k = (b % 8) / 8
            cut = {'intro': 500 + 700 * k, 'break': 900, 'build': 600 + 5200 * k ** 2}[p]
            for n in c[1]:
                M.add(saws(mid(n), bar + .2, cut, .3 if p != 'build' else .02, .3), t0, .16 if p != 'build' else .3, 0, 'duckwet' if p != 'build' else 'duck')
            if p != 'intro':
                M.add(sub(mid(c[0] - 12), bar), t0, .24, 0, 'duck')
        if p == 'build':
            k = b % 8
            if k < 7:
                for i in range(4 if k < 2 else 8 if k < 4 else 16):
                    n = 4 if k < 2 else 8 if k < 4 else 16
                    M.add(SN, t0 + i * bar / n, .12 + .045 * k, 0, 'dry')
            else:
                for i in range(16):
                    if i < 12:
                        M.add(SN, t0 + i * st, .42, 0, 'dry')
                M.add(DB, t0 + 12 * st, 1.1)
                M.add(DB, t0 + 14 * st, 1.1)
        if p in ('drop', 'break', 'verse') and b % 8 == 0:
            M.add(crash(), t0, .34, .2, 'wet')
            M.add(crash(), t0, .3, -.2)
        if p == 'drop' and b % 4 == 3:
            # a hall full of people: hey!
            t = T(.26)
            h = sum(filt(2 * ((t * f) % 1) - 1, 'band', [500, 2300]) for f in (147, 165, 196, 220, 262, 311))
            h = (h + filt(noise(.26), 'band', [700, 2600]) * 2) * np.minimum(1, t / .02) * np.exp(-t * 9)
            for q in (1.5, 3.5):
                M.add(h, beat(q), .13, 0, 'dry')
                M.add(h, beat(q), .16, 0, 'wet')
    # risers into the drops
    for s in (16, 48):
        d = 8 * bar - spb
        t = T(d)
        x = noise(d)
        y = np.zeros(len(x))
        n = 60
        for i in range(n):
            a, z = i * len(x) // n, (i + 1) * len(x) // n
            y[a:z] = filt(x[max(0, a - 2000):z], 'band', [300 * 22 ** (i / n), 900 * 16 ** (i / n)])[-(z - a):]
        f = 220 * 2 ** (3 * t / d)
        y = y * .5 + .12 * np.sin(2 * np.pi * np.cumsum(f) / SR)
        M.add(y * (t / d) ** 2, s * bar, .5, 0, 'wet')
    # bansuri over the break
    B = [(0, 69, 3), (3, 72, 1), (4, 74, 2.5), (6.5, 72, .5), (7, 69, 1), (8, 76, 3), (11, 74, 1), (12, 72, 2), (14, 71, 2), (16, 69, 3), (19, 72, 1), (20, 74, 2), (22, 76, 2), (24, 79, 3), (27, 76, 1), (28, 74, 3.6)]
    F = flute(B, spb)
    M.add(F, 40 * bar, .2, -.1, 'dry')
    M.add(F, 40 * bar, .17, .1, 'wet')
    t = np.arange(M.n) / SR
    duck = np.ones(M.n)
    for q in duckt:
        i = int(q * SR)
        k = min(int(.34 * SR), M.n - i)
        u = np.arange(k) / SR
        duck[i:i + k] = np.minimum(duck[i:i + k], .16 + .84 * np.clip(u / .3, 0, 1) ** 1.3)
    x = M.out(duck, 1.7, .2)[:, : int((76 * bar + 1.5) * SR)]
    master(x, 'tarang', -15)
    return {'file': 'tarang', 'title': 'Tarang', 'bpm': bpm, 'len': round(76 * bar + 1.5, 2), 'parts': [[round(s * bar, 3), n] for n, s in PARTS], 'lead': lead, 'flute': [[round(40 * bar + b * spb, 3), m, round(l * spb, 3)] for b, m, l in B]}


# ================================================================ "Dhoop": the band
def dhoop():
    bpm, spb = 92, 60 / 92
    bar = spb * 4
    PARTS = [('intro', 0), ('verse', 4), ('chorus', 12), ('verse', 20), ('chorus', 28), ('solo', 36), ('chorus', 40), ('outro', 44), ('end', 46)]
    part = lambda b: [n for n, s in PARTS if s <= b][-1]
    M = Mix(46 * bar + 3)
    CH = [(40, [52, 59, 64, 67, 71]), (36, [48, 55, 60, 64, 67]), (43, [55, 59, 62, 67, 71]), (38, [50, 57, 62, 66, 69])]
    K, S, H, O = kick(.9), snare(), hat(), hat(True)
    lead = []
    for b in range(46):
        t0, p, c = b * bar, part(b), CH[b % 4]
        full = p in ('chorus', 'solo')
        # acoustic guitar, down down-up up-down-up
        if p != 'outro' or b == 44:
            for q, up, v in ((0, 0, 1), (1, 0, .7), (1.5, 1, .55), (2.5, 1, .6), (3, 0, .8), (3.5, 1, .5)):
                for s in (-1, 1):
                    for j, n in enumerate(c[1][::-1] if up else c[1]):
                        M.add(pluck(mid(n), 1.5, .45, .994), t0 + q * spb + j * .013 + (.012 if s > 0 else 0), .1 * v * (.6 if full else 1), .55 * s, 'wet' if j % 2 else 'dry')
        if p != 'intro' and p != 'outro':
            for q in ((0, 2, 2.5) if not full else (0, .75, 2, 2.5)):
                M.add(K, t0 + q * spb, .8 if full else .55)
            for q in (1, 3):
                M.add(S, t0 + q * spb, .6 if full else .3, .05)
                M.add(S, t0 + q * spb, .2, 0, 'wet')
            for i in range(8):
                M.add(O if full and i % 2 == 0 else H, t0 + i * spb / 2, .15 if full else .13, .35)
            if b + 1 < 46 and part(b + 1) != p:
                for i in range(8):
                    M.add(S if i % 2 else dhol(True), t0 + (2 + i * .25) * spb, .35 + i * .04, (i - 4) * .12)
            for q, l in ((0, 1.4), (1.5, .9), (2.5, 1.4)):
                M.add(np.tanh(pluck(mid(c[0]), l * spb, .35, .997) * 1.6), t0 + q * spb, .5 if full else .4, 0)
        if full and (b == 12 or b == 28 or b == 36 or b == 40):
            M.add(crash(), t0, .4, 0, 'wet')
            M.add(crash(), t0, .3, .3)
        if full:
            for s, sd in ((-1, 3), (1, 8)):
                g = np.zeros(int((bar + .1) * SR))
                for q, l in ((0, 1.45), (1.5, .95), (2.5, 1.5)):
                    for n in (c[0] + 0, c[0] + 7, c[0] + 12):
                        z = pluck(mid(n), l * spb, .8, .9992, n * 31 + sd)
                        i = int(q * spb * SR)
                        g[i:i + len(z)] += z[: len(g) - i]
                g = filt(filt(np.tanh(filt(g, 'high', 110) * 7), 'low', 3900, 4), 'high', 100)
                M.add(g, t0 + (.009 if s > 0 else 0), .34, .85 * s)
        if p in ('chorus', 'verse', 'solo'):
            for n in c[1][1:4]:
                M.add(saws(mid(n + (12 if full else 0)), bar + .3, 1500 if full else 800, .25, .4, 5), t0, .05, 0, 'wet')
    V = [(0, 71, 1.5), (1.5, 74, .5), (2, 76, 2), (4, 79, 1), (5, 76, 1), (6, 74, 2), (8, 71, 1.5), (9.5, 74, .5), (10, 74, 2), (12, 69, 1), (13, 71, 1), (14, 69, 1.8)]
    CO = [(0, 76, 1), (1, 79, .5), (1.5, 81, 1), (2.5, 79, 1.5), (4, 76, 1), (5, 74, .5), (5.5, 76, 2), (8, 74, 1), (9, 76, .5), (9.5, 79, 1), (10.5, 83, 1.5), (12, 81, 1), (13, 79, .5), (13.5, 78, 1), (14.5, 74, 1.3)]
    SO = [(0, 83, .5), (.5, 81, .5), (1, 79, .5), (1.5, 81, 1), (2.5, 83, .5), (3, 86, 1), (4, 88, 1.5), (5.5, 86, .5), (6, 83, .5), (6.5, 81, .5), (7, 79, 1), (8, 79, .5), (8.5, 81, .5), (9, 83, .5), (9.5, 86, .5), (10, 91, 1.5), (11.5, 88, .5), (12, 86, .5), (12.5, 83, .5), (13, 81, .5), (13.5, 83, .5), (14, 81, 1.8)]
    for s in (4, 8, 20, 24):
        F = flute(V, spb)
        M.add(F, s * bar, .15, 0)
        M.add(F, s * bar, .11, 0, 'wet')
    for s, N in ((12, CO), (16, CO), (28, CO), (32, CO), (36, SO), (40, CO)):
        G = lead_guitar(N, spb)
        M.add(G, s * bar, .36, .08)
        M.add(G, s * bar, .2, -.1, 'wet')
        lead += [[round(s * bar + b * spb, 3), m, round(l * spb, 3)] for b, m, l in N]
    for n in CH[0][1]:
        M.add(pluck(mid(n), 5, .5, .998), 45 * bar, .22, (n - 60) * .04, 'wet')
    x = M.out(np.ones(M.n), 1.9, .24)[:, : int((46 * bar + 2) * SR)]
    master(x, 'dhoop', -16)
    return {'file': 'dhoop', 'title': 'Dhoop', 'bpm': bpm, 'len': round(46 * bar + 2, 2), 'parts': [[round(s * bar, 3), n] for n, s in PARTS], 'lead': lead}


if __name__ == '__main__':
    d = {'dj': tarang(), 'band': dhoop()}
    json.dump(d, open(HERE + '/data/fest.json', 'w'), separators=(',', ':'))
    print('notes', len(d['dj']['lead']), len(d['band']['lead']))
