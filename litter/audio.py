"""Code-made background music + sound effects for the kittens video -> music.wav, sfx.wav (44.1 kHz mono)."""
import numpy as np, wave, os, json, random

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
WT = json.load(open(os.path.join(HERE, 'words_t.json')))
T = json.load(open(os.path.join(HERE, 'times.json')))
DUR = WT['duration'] + 0.3
N = int(SR * DUR)
R = random.Random(7)
RNG = np.random.default_rng(3)


def save(name, x):
    x = np.clip(x, -1, 1)
    with wave.open(os.path.join(HERE, name), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def note(freq, dur, amp=1.0, decay=5.0, harm=(1, .45, .2, .08)):
    t = np.arange(int(SR * dur)) / SR
    y = sum(a * np.sin(2 * np.pi * freq * (i + 1) * t) for i, a in enumerate(harm))
    return amp * y * np.exp(-decay * t) * np.minimum(1, t / 0.004)


def add(buf, sig, t):
    i = int(t * SR)
    if i < 0 or i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i]


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------- music: soft pluck pattern, 100 bpm, two chord loops
music = np.zeros(N)
beat = 60 / 100
loopA = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]   # C G Am F
loopB = [(53, 57, 60), (55, 59, 62), (52, 55, 59), (57, 60, 64)]   # F G Em Am
pattern = [0, 2, 1, 2, 0, 2, 1, 2]
t, bar = 0.0, 0
while t < DUR:
    sec = (bar // 8) % 3
    ch = (loopB if sec == 1 else loopA)[bar % 4]
    add(music, note(hz(ch[0] - 24), beat * 4, .5, 1.2, (1, .3, .05)), t)
    for k, p in enumerate(pattern):
        add(music, note(hz(ch[p] + 12), beat, .2, 7, (1, .5, .25, .1)), t + k * beat / 2)
    if bar % 2 == 1 and bar > 1:
        mel = [ch[2] + 12, ch[1] + 12, ch[2] + 14, ch[2] + 12] if sec != 1 else [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
        for k, m in enumerate(mel):
            add(music, note(hz(m + 12), beat * .9, .1, 5, (1, .2)), t + 2 * beat + k * beat / 2)
    if bar > 0:
        for k in range(8):
            n = RNG.standard_normal(int(SR * .05)) * np.exp(-np.arange(int(SR * .05)) / SR * 90)
            add(music, n * (.045 if k % 2 else .025), t + k * beat / 2)
    t += beat * 4
    bar += 1
music /= np.abs(music).max()
fade = np.ones(N)
fo = int(SR * 2.5)
fade[-fo:] = np.linspace(1, 0, fo)
fade[:int(SR * .4)] = np.linspace(0, 1, int(SR * .4))
save('music.wav', music * fade * 0.9)

# ---------------- sfx
sfx = np.zeros(N)


def pop(t, f0=900, amp=.55):
    n = int(SR * .09)
    tt = np.arange(n) / SR
    f = f0 * (1 + 1.4 * np.exp(-tt * 60))
    add(sfx, amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 45), t)


def ding(t, amp=.32):
    for m, d in ((84, 0), (91, .07)):
        add(sfx, note(hz(m), .7, amp, 6, (1, .3, .1)), t + d)


def buzz(t):
    n = int(SR * .35)
    tt = np.arange(n) / SR
    y = np.sign(np.sin(2 * np.pi * 150 * tt)) * .5 + np.sin(2 * np.pi * 300 * tt) * .3
    add(sfx, .18 * y * np.exp(-tt * 6) * np.minimum(1, tt / .01), t)
    add(sfx, .18 * y * np.exp(-tt * 6) * np.minimum(1, tt / .01), t + .18)


def smooth_noise(n, c0, c1, seed):
    noise = np.random.default_rng(seed).standard_normal(n)
    out = np.zeros(n)
    a = 0.0
    cs = np.linspace(c0, c1, n)
    for i in range(n):
        a += cs[i] * (noise[i] - a)
        out[i] = a
    return out / (np.abs(out).max() + 1e-9)


def whoosh(t, up=True, dur=.45, amp=.3):
    n = int(SR * dur)
    tt = np.arange(n) / SR
    out = smooth_noise(n, .05 if up else .55, .55 if up else .05, int(t * 100))
    add(sfx, amp * out * np.sin(np.pi * tt / dur) ** 2, t)


def poof(t, amp=.45):
    n = int(SR * .5)
    tt = np.arange(n) / SR
    out = smooth_noise(n, .35, .03, int(t * 77))
    add(sfx, amp * out * np.exp(-tt * 7) * np.minimum(1, tt / .005), t)
    pop(t, 650, .35)


def thud(t, amp=.5, f=110):
    n = int(SR * .3)
    tt = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * tt * (1 + .5 * np.exp(-tt * 30))) * np.exp(-tt * 18)
    y += .25 * np.random.default_rng(int(t)).standard_normal(n) * np.exp(-tt * 70)
    add(sfx, amp * y, t)


def wood(t, amp=.45):
    thud(t, amp, 180)
    n = int(SR * .12)
    tt = np.arange(n) / SR
    add(sfx, amp * .4 * np.sin(2 * np.pi * 620 * tt) * np.exp(-tt * 40), t)


def mew(t, amp=.12, f0=None, dur=None):
    """tiny kitten mew: rising-then-falling pitch, nasal harmonics"""
    f0 = f0 or R.uniform(780, 1000)
    dur = dur or R.uniform(.28, .45)
    n = int(SR * dur)
    u = np.arange(n) / n
    f = f0 * (0.82 + 0.4 * np.sin(np.pi * u ** 0.8)) * (1 + .015 * np.sin(2 * np.pi * 28 * u * dur))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(a * np.sin(k * ph) for k, a in enumerate((1, .7, .45, .3, .15, .08), 1))
    env = np.minimum(1, u / .08) * np.minimum(1, (1 - u) / .35)
    add(sfx, amp * y * env / 2.2, t)


# ---------------- litter demo events
for k, key in enumerate(['two', 'three']):
    poof(T[key] - 0.12)
    pop(T[key] - 0.05, 900)
pop(T['crazy'], 1100)
pop(T['dirty'] - 0.1, 600)
buzz(T['dirty'] + 0.2)
mew(T['dirty'] + 1.3, .14)
whoosh(T['dirty'] + 1.9, True, .4, .15)
buzz(T['sofa'] - 0.1)
for key, f in (('rule', 1000), ('onecat', 1100), ('twocats', 1200)):
    pop(T[key] + (0.9 if key == 'rule' else -0.1), f)
mew(T['twocats'] - 0.3, .1)
pop(T['food'] - 0.6, 800)
whoosh(T['never'] - 0.1, True, .4, .2)
thud(T['never'] + 0.5, .3, 200)
buzz(T['never'] + 0.5)
whoosh(T['eat'] + 0.9, False, .5, .2)
ding(T['eat'] + 1.4)
whoosh(T['both'] - 0.2, True, .35, .18)
thud(T['both'] + 0.4, .35, 180)
pop(T['count'] - 0.3, 700)
buzz(T['big'] + 0.2)
whoosh(T['washer'] - 0.3, True, .5, .2)
thud(T['washer'] + 1.4, .3, 180)
thud(T['washer'] + 1.75, .25, 150)
# washer rumble, then the bang
tt = np.arange(int(SR * (T['bang'] + 0.9 - T['washer'] - 1.4))) / SR
n = len(tt)
add(sfx, .14 * (np.sin(2 * np.pi * 48 * tt) + .5 * smooth_noise(n, .06, .06, 21)) * np.minimum(1, tt / .8) * np.minimum(1, (tt[-1] - tt) / .2 + 1e-3), T['washer'] + 1.4)
thud(T['bang'] - 0.02, 1.0, 70)
thud(T['bang'] + 0.05, .7, 130)
add(sfx, .5 * np.random.default_rng(5).standard_normal(int(SR * .4)) * np.exp(-np.arange(int(SR * .4)) / SR * 12), T['bang'] - 0.02)
mew(T['bang'] + 0.15, .2, 900, .35)
whoosh(T['bang'] + 0.3, True, .4, .25)
buzz(T['trust'] - 0.4)
for k, key in enumerate(['quiet', 'quiet']):
    whoosh(T['quiet'] + 0.2 + 0.3 * k, True, .5, .18)
ding(T['quiet'] + 1.4)
ding(T['quiet'] + 1.7, .25)
pop(T['scoop'] - 0.3, 1000)
add(sfx, .1 * smooth_noise(int(SR * 1.2), .3, .3, 31) * np.hanning(int(SR * 1.2)), T['scoop'] - 0.2)
thud(T['happy'] - 0.3, .25, 160)
ding(T['happy'] - 0.1)
mew(T['happy'] + 0.6, .12)
ding(T['fewer'])
# soft footsteps while the cat walks
for t0, t1 in ((T['picky'] - 0.4, T['picky'] + 1.4), (T['dirty'] + 1.8, T['sofa'] - 0.4), (T['rule'] + 0.3, T['rule'] + 3.0),
               (T['where'] + 0.3, T['where'] + 2.0), (T['side'] - 0.3, T['side'] + 2.0), (T['washer'] + 0.2, T['washer'] + 1.4),
               (T['bang'] + 0.5, T['bang'] + 2.2), (T['doit'] - 0.3, T['happy'] - 0.7)):
    tp = t0
    while tp < t1:
        thud(tp, .07, 300)
        tp += 0.23
save('music.wav', music)
save('sfx.wav', sfx)
print('audio ok', DUR)
