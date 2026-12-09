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


# pops for labels / badges / cards (same times as overlay.py)
for k in ('day1', 'nbox', 'week1', 'ninety', 'high', 'lamplbl', 'bedlbl', 'weeks3', 'inches', 'guard', 'penlbl', 'litterlbl',
          'mushlbl', 'between', 'scare'):
    pop(T[k], R.choice([800, 950, 1100]))
pop(T['climb'] - 0.1, 900)
for k in ('weigh', 'gain', 'double'):
    pop(T[k] + 0.3, 1000, .6)
pop(T['scalelbl'], 1200)
for k in ('eating', 'peeing'):
    pop(T[k], 1300, .45)
ding(T['outside'] + 0.9)
buzz(T['gain'] + 0.1)
buzz(T['suff'])
pop(T['sitting'], 520, .6)
pop(T['findout'], 700)
for k in ('day10', 'week3', 'week4', 'week8'):
    whoosh(T[k] - .2, True, .4, .25)
    pop(T[k], 1200, .45)
for tp in (T['build'] - .15, T['fabric'] - .1, T['outside'] - .1, T['learn'] - .3, T['food'] + 1.05):
    poof(tp)
# kittens drop into the box at the start, box pieces, thuds
for i in range(5):
    pop(0.35 + 0.16 * i + 0.33, 1400 + 120 * i, .35)
for i in range(4):
    thud(T['card'] - 0.1 + 0.12 * i + 0.2, .2, 160)
whoosh(T['tumble'] + 0.2, False, .6, .2)
thud(T['floor'], .5, 95)
wood(T['build'] + 0.25)
for i in range(4):
    wood(T['wooden'] + 0.25 * i + 0.25, .35)
thud(T['climb'] + 0.8, .3, 120)
thud(T['step'] + 0.6, .3, 120)
thud(T['lamp'] + 0.5, .4, 140)
whoosh(T['blanket'] - .1, False, .4, .22)
whoosh(T['fabric'] + .1, False, .4, .22)
thud(T['drinks'] - 0.3, .3, 260)
splash_t = T['fall'] + 0.65
n = int(SR * .5); tt = np.arange(n) / SR
add(sfx, .35 * np.random.default_rng(5).standard_normal(n) * np.exp(-tt * 9), splash_t)
thud(T['outside'] + 0.5, .3, 220)
wood(T['rail'] + 0.15, .35)
for i in range(7):
    wood(T['setup'] - 0.3 + i * 0.1 + 0.25, .16)
thud(T['litter'] + 0.4, .3, 180)
thud(T['kfood'], .3, 240)
n = int(SR * 1.0); tt = np.arange(n) / SR
add(sfx, .12 * smooth_noise(n, .2, .2, 9) * np.minimum(1, tt / .1) * np.minimum(1, (1 - tt) / .2), T['mashed'] - 0.1)
pop(T['toys'] + 0.5, 900)
# washing machine hum
n = int(SR * 2.0); tt = np.arange(n) / SR
add(sfx, .12 * (np.sin(2 * np.pi * 55 * tt) + .4 * smooth_noise(n, .05, .05, 11)) * np.minimum(1, tt / .3) * np.minimum(1, (2 - tt) / .3), T['hear'])
# hiss
n = int(SR * .7); tt = np.arange(n) / SR
add(sfx, .16 * np.random.default_rng(12).standard_normal(n) * np.minimum(1, tt / .05) * np.exp(-tt * 3), T['hiss'] + 0.2)
# mews
for k in range(4):
    mew(1.4 + k * .45, .08)
tp = T['floor'] + 0.4
while tp < T['build'] - .3:
    mew(tp, .16, R.uniform(850, 1000), R.uniform(.4, .55)); tp += R.uniform(.7, 1.0)
tp = T['huddle'] + 1.6
while tp < T['lamp']:
    mew(tp, .12, R.uniform(800, 1000), R.uniform(.35, .5)); tp += R.uniform(.5, .9)
for tp in (T['findout'], T['findout'] + .7, T['fall'] + .7, T['fall'] + 1.2, T['pushed'] + .2, T['trapped'], T['trapped'] + .8, T['wood']):
    mew(tp, .13)
tp = T['bedlbl']
while tp < T['week3']:
    if R.random() < .6:
        mew(tp, R.uniform(.05, .08))
    tp += R.uniform(3.0, 5.0)
tp = T['week3']
while tp < T['end']:
    mew(tp, R.uniform(.06, .1), R.uniform(650, 850), R.uniform(.2, .32)); tp += R.uniform(1.0, 2.2)
save('sfx.wav', sfx)
print('audio ok', DUR)
