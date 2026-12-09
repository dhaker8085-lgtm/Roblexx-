"""Code-made background music + sound effects -> music.wav, sfx.wav (44.1 kHz mono)."""
import numpy as np, wave, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
DUR = 25.6
N = int(SR * DUR)
R = random.Random(5)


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
    env = np.exp(-decay * t) * np.minimum(1, t / 0.004)
    return amp * y * env


def add(buf, sig, t):
    i = int(t * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[:j - i]


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------- music: light pluck pattern, C - G - Am - F, 104 bpm
music = np.zeros(N)
bpm = 104
beat = 60 / bpm
chords = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]
pattern = [0, 2, 1, 2, 0, 2, 1, 2]
t = 0.0
bar = 0
while t < DUR:
    ch = chords[bar % 4]
    add(music, note(hz(ch[0] - 24), beat * 4, .55, 1.2, (1, .3, .05)), t)  # bass
    for k, p in enumerate(pattern):
        add(music, note(hz(ch[p] + 12), beat, .22, 7, (1, .5, .25, .1)), t + k * beat / 2)
    if bar % 2 == 1:  # little melody hook
        for k, m in enumerate([ch[2] + 12, ch[1] + 12, ch[2] + 14, ch[2] + 12]):
            add(music, note(hz(m + 12), beat * .9, .12, 5, (1, .2)), t + 2 * beat + k * beat / 2)
    for k in range(8):  # shaker
        n = np.random.default_rng(bar * 8 + k).standard_normal(int(SR * .05)) * np.exp(-np.arange(int(SR * .05)) / SR * 90)
        add(music, n * (.05 if k % 2 else .03), t + k * beat / 2)
    t += beat * 4
    bar += 1
music /= np.abs(music).max()
fade = np.ones(N)
fo = int(SR * 1.2)
fade[-fo:] = np.linspace(1, 0, fo)
fade[:int(SR * .3)] = np.linspace(0, 1, int(SR * .3))
save('music.wav', music * fade * 0.9)

# ---------------- sfx
sfx = np.zeros(N)


def pop(t, f0=900, amp=.6):
    n = int(SR * .09)
    tt = np.arange(n) / SR
    f = f0 * (1 + 1.4 * np.exp(-tt * 60))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 45)
    add(sfx, amp * y, t)


def ding(t):
    for m, d in ((84, 0), (91, .07)):
        add(sfx, note(hz(m), .7, .35, 6, (1, .3, .1)), t + d)


def whoosh(t, up=True, dur=.45, amp=.35):
    n = int(SR * dur)
    tt = np.arange(n) / SR
    noise = np.random.default_rng(int(t * 100)).standard_normal(n)
    # crude band sweep: moving average with changing window via two-pole smoothing
    out = np.zeros(n)
    a = 0.0
    for i in range(n):
        k = (i / n) if up else (1 - i / n)
        c = 0.05 + 0.5 * k
        a += c * (noise[i] - a)
        out[i] = a
    env = np.sin(np.pi * tt / dur) ** 2
    add(sfx, amp * out * env / (np.abs(out).max() + 1e-9), t)


def peep(t, amp=.12):
    n = int(SR * .11)
    tt = np.arange(n) / SR
    f = 3300 + 1300 * np.sin(np.pi * tt / .11)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / .11) ** 2
    add(sfx, amp * y, t)


def clunk(t):
    n = int(SR * .25)
    tt = np.arange(n) / SR
    y = np.sin(2 * np.pi * 140 * tt) * np.exp(-tt * 22) + .3 * np.random.default_rng(1).standard_normal(n) * np.exp(-tt * 60)
    add(sfx, .45 * y, t)


for tp in (2.83, 4.8, 7.42, 8.99, 13.35, 13.85, 17.29, 23.2):
    pop(tp, R.choice([800, 950, 1100]))
pop(11.08, 700, .7)
ding(19.31)
whoosh(8.45, up=False)
clunk(9.0)
whoosh(20.0, dur=.5, amp=.25)
whoosh(21.1, up=True, dur=.6)
# chick peeps sprinkled through, in pairs
tp = 0.6
while tp < 24.5:
    peep(tp, R.uniform(.06, .11))
    if R.random() < .6:
        peep(tp + .16, R.uniform(.05, .09))
    tp += R.uniform(1.2, 2.6)
save('sfx.wav', sfx)
print('audio ok')
