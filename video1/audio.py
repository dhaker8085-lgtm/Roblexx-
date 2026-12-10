"""audio.py - music and sound effects for the full video, all made from scratch with numpy (no sound files, no licences).
Every sound is placed by render.SFX, so it always matches the picture. Mixes it with voice/voice_full.wav.
  python audio.py        -> out/mix.wav (loudness -14 LUFS), takes 1-3 minutes
Sound names used by render.py: see play() below ('powerturn' = the start of a power turn)."""
import numpy as np, json, subprocess, wave, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.signal import butter, sosfilt, oaconvolve   # overlap-add: works in small blocks, needs little memory
import render as RD

SR = 48000
TOTAL = RD.TOTAL
N = int(TOTAL * SR)
rng = np.random.RandomState(7)
sfx = np.zeros((N + SR * 5, 2), np.float32)
mus = np.zeros((N + SR * 5, 2), np.float32)
send = np.zeros((N + SR * 5, 2), np.float32)


def tt(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def filt(x, kind, f, o=2): return sosfilt(butter(o, np.array(f) / (SR / 2), kind, output='sos'), x)
def env(n, a=.003, dec=8.): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-dec * t)
def sweep(f0, f1, d, curve=1.): t = tt(d); f = f0 + (f1 - f0) * (t / d) ** curve; return np.sin(2 * np.pi * np.cumsum(f) / SR)


def put(bus, t, x, g=1., pan=0., rev=0.):
    k = int(t * SR)
    if k < 0 or k >= N: return
    x = np.asarray(x, np.float32)[:len(bus) - k]
    st = np.stack([x * min(1, 1 - pan), x * min(1, 1 + pan)], 1) * g
    bus[k:k + len(x)] += st
    if rev: send[k:k + len(x)] += st * rev


def boom(size=1., pitch=1.):
    t = tt(1.5)
    sub = np.sin(2 * np.pi * np.cumsum(34 * pitch + 120 * pitch * np.exp(-t * 16)) / SR) * np.exp(-t * 4.2)
    cr = filt(noise(1.5), 'low', 2600 * pitch) * np.exp(-t * 9)
    return np.tanh(1.8 * (sub * 1.1 + cr * .9 + filt(noise(1.5), 'high', 1800) * np.exp(-t * 34) * .5)) * size


def splat(g=1.):
    x = np.zeros(int(.5 * SR))
    for i in range(9):
        b = sweep(rng.uniform(300, 900), rng.uniform(90, 240), .09) * env(int(.09 * SR), .002, 34)
        k = int(rng.uniform(0, .3) * SR)
        x[k:k + len(b)] += b[:len(x) - k] * rng.uniform(.3, .8)
    return (x + filt(noise(.5), 'band', [250, 1500]) * env(int(.5 * SR), .004, 14) * .6) * g


def whoosh(d=.5, f0=300, f1=3800):
    n = int(d * SR)
    x, out = noise(d), np.zeros(n)
    for i in range(0, n, 1024):
        f = f0 + (f1 - f0) * np.sin(np.pi * i / n) ** 1.2
        m = len(out[i:i + 1024])
        out[i:i + 1024] = filt(x[max(0, i - 2048):i + 1024], 'band', [f * .6, min(f * 1.6, 20000)])[-m:]
    return out * np.sin(np.pi * np.arange(n) / n) ** 1.4


def click(f=1500, d=.06): return (sweep(f, f * .55, d) + .5 * filt(noise(d), 'band', [900, 5000])) * env(int(d * SR), .001, 60)
def wood(p=1.): return sweep(330 * p, 170 * p, .12) * env(int(.12 * SR), .001, 38) + .6 * filt(noise(.12), 'band', [700, 3200]) * env(int(.12 * SR), .001, 75)
def popup(f=420): return sweep(f, f * 2.3, .1, .6) * env(int(.1 * SR), .002, 24)


def impact(g=1.):
    t = tt(1.6)
    return (np.sin(2 * np.pi * np.cumsum(46 + 60 * np.exp(-t * 20)) / SR) * np.exp(-t * 3.2) + filt(noise(1.6), 'low', 900) * np.exp(-t * 13) * .8) * g


def sting(notes=(146.8, 155.6, 220), d=1.1):
    t = tt(d)
    x = sum(np.sign(np.sin(2 * np.pi * f * t)) * .3 + np.sin(2 * np.pi * f * 2.01 * t) * .3 for f in notes)
    return filt(x, 'low', 2400) * env(len(t), .004, 4.5) * .5


def riser(d, f0=90, f1=900):
    t = tt(d)
    u = t / d
    s = np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** u) / SR) + .6 * np.sin(2 * np.pi * np.cumsum(1.5 * f0 * (f1 / f0) ** u) / SR)
    return (s * .5 + filt(noise(d), 'high', 2500) * .25 * u) * u ** 1.5


def fuse(d):
    d = max(.3, d)
    x = riser(d, 130, 760) * .5
    k = 0.
    while k < d - .06:
        u = k / d
        b = sweep(260 + 700 * u, 520 + 1300 * u, .05) * env(int(.05 * SR), .002, 40)
        i = int(k * SR)
        x[i:i + len(b)] += b[:len(x) - i] * (.35 + .4 * u)
        k += .17 - .12 * u
    return x


def scream(d=1.5):
    t = tt(d)
    f = 620 + 260 * np.minimum(1, t * 5) + 45 * np.sin(2 * np.pi * 23 * t) + 30 * np.cumsum(rng.uniform(-1, 1, len(t))) / 90
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * .5 + np.sin(ph * 1.503) * .4 + noise(d) * .5
    x = filt(x, 'band', [750, 1500]) + filt(x, 'band', [2300, 3800]) * .9
    return np.tanh(x * 2.2) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .4) * .5


def growl(d=1.1, f=72):
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + .12 * np.sin(2 * np.pi * 27 * t)) * (1 - .3 * t / d)) / SR
    x = np.tanh(3 * np.sin(ph) + 1.5 * np.sin(ph * 2.02)) + noise(d) * .35 * (.5 + .5 * np.sin(2 * np.pi * 31 * t))
    return filt(x, 'band', [110, 1500]) * np.sin(np.pi * np.minimum(1, t / d)) ** .6


def neigh(d=1.):
    t = tt(d)
    f = 900 * np.exp(-t * .9) * (1 + .09 * np.sin(2 * np.pi * 13 * t)) + 120
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * .4 + np.sin(ph * .5) * .4 + noise(d) * .25
    return filt(x, 'band', [400, 3200]) * np.minimum(1, t / .04) * np.minimum(1, (d - t) / .35) * (.75 + .25 * np.sin(2 * np.pi * 13 * t))


def creak(d=1.3):
    x = np.zeros(int(d * SR))
    k = 0.
    while k < d - .03:
        u = k / d
        b = filt(noise(.02), 'band', [380 + 500 * np.sin(u * 5) ** 2, 1500]) * env(int(.02 * SR), .001, 160)
        i = int(k * SR)
        x[i:i + len(b)] += b
        k += .008 + .016 * abs(np.sin(u * 7))
    return x


def bell(f=880, d=1.2):
    t = tt(d)
    return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for m, a, k in ((1, .6, 3), (2.01, .3, 4.5), (3.02, .18, 7), (4.7, .08, 11)))


def heart():
    x = np.zeros(int(.5 * SR))
    for a, g in ((0, 1), (.17, .7)):
        b = sweep(78, 40, .16) * env(int(.16 * SR), .006, 17) * g
        x[int(a * SR):int(a * SR) + len(b)] += b
    return x


def wind(d):
    t = tt(d)
    return filt(noise(d), 'band', [320, 760]) * (.5 + .5 * np.sin(2 * np.pi * .7 * t)) * np.sin(np.pi * t / d)


def crunch():
    x = np.zeros(int(.5 * SR))
    for a in (0, .13, .27):
        b = filt(noise(.09), 'band', [500, 3800]) * env(int(.09 * SR), .001, 42) + sweep(180, 90, .09) * env(int(.09 * SR), .001, 30)
        k = int(a * SR)
        x[k:k + len(b)] += b
    return x


def bones(d=.2):
    x = np.zeros(int(d * SR) + 4800)
    for i in range(6):
        b = click(1500 + 260 * i, .035)
        k = int(i * d / 6 * SR)
        x[k:k + len(b)] += b * .8
    return x


def skitter(d=.9, rate=46, f=2600):
    """many tiny legs"""
    x = np.zeros(int(d * SR) + 2400)
    k = 0.
    while k < d:
        b = filt(noise(.014), 'band', [f * .6, min(19000, f * rng.uniform(1.2, 2.2))]) * env(int(.014 * SR), .0006, 260) * rng.uniform(.35, 1)
        i = int(k * SR)
        x[i:i + len(b)] += b
        k += rng.uniform(.35, 1.6) / rate
    return x


def scratchy(d=.5):
    t = tt(d)
    return filt(noise(d), 'band', [900, 4200]) * (.25 + .75 * (np.sin(2 * np.pi * 8.5 * t) > 0)) * np.sin(np.pi * t / d) ** .5


def steam(d=1.1):
    """the beetle's spray really comes out in very fast pulses"""
    t = tt(d)
    pulse = .55 + .45 * np.sign(np.sin(2 * np.pi * 62 * t))
    return (filt(noise(d), 'band', [1200, 9000]) * pulse + filt(noise(d), 'low', 700) * .9) * np.minimum(1, t / .015) * np.exp(-t * 2.1)


def hiss(d=1.2):
    t = tt(d)
    return filt(noise(d), 'high', 3400) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / min(.4, d * .6))


def sizzle(d=.9):
    t = tt(d)
    x = filt(noise(d), 'high', 4200) * .35
    for _ in range(26):
        b = filt(noise(.012), 'band', [2500, 9000]) * env(int(.012 * SR), .0005, 300)
        i = int(rng.uniform(0, d - .02) * SR)
        x[i:i + len(b)] += b * rng.uniform(.5, 1.4)
    return x * np.exp(-t * 2.8)


def boing(f=230, d=.7):
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + .55 * np.exp(-t * 5) * np.sin(2 * np.pi * 15 * t))) / SR
    return (np.sin(ph) + .4 * np.sin(2 * ph)) * np.exp(-t * 5) * .8


def zipp(f0=500, f1=3000, d=.28):
    return (sweep(f0, f1, d, 1.4) * .4 + filt(noise(d), 'band', [1800, 7000]) * .5) * np.sin(np.pi * tt(d) / d)


def chirp(f=2400, n=3):
    x = np.zeros(int((n * .07 + .08) * SR))
    for k in range(n):
        b = sweep(f, f * 1.25, .05) * env(int(.05 * SR), .004, 45)
        i = int(k * .07 * SR)
        x[i:i + len(b)] += b
    return x


def rattle_can():
    x = np.zeros(int(.5 * SR))
    for k in range(5):
        b = bell(2100 + 500 * (k % 2), .07) * .5
        i = int((.02 + k * .075) * SR)
        x[i:i + len(b)] += b
    return x


def play(t, name, *a):
    S = lambda dt, x, g=1., pan=0., rev=0.: put(sfx, t + dt, x, g, pan, rev)
    if name == 'slide': S(0, whoosh(.2, 400, 1500), .13)
    elif name == 'land': S(0, wood(), .85)
    elif name == 'gallop_end': S(0, impact(.8), .85, 0, .3); S(0, wood(.8), .8)
    elif name == 'duck': [S(.1 * k, popup(560 - 90 * k), .32) for k in range(3)]
    elif name == 'victory': [S(.12 * k, bell(f, 1.6), .26, .2 * k - .3, .6) for k, f in enumerate((523.3, 659.3, 784, 1046.5))]; S(.48, impact(), .7, 0, .5)
    elif name == 'swarm': S(0, skitter(.85, 80), .95, -.15); S(.05, skitter(.7, 60, 3600), .7, .2); S(.25, crunch(), .55); S(0, growl(.7, 150), .16)
    elif name == 'hop': S(0, whoosh(.36, 500, 3600), .6); S(0, popup(240 + 110 * a[0]), .5); S(.02, chirp(1700 + 350 * a[0], 2), .12)
    elif name == 'munch': S(0, crunch(), 1.); S(0, wood(.9), .7); S(.04, splat(.4), .4)
    elif name == 'charge': S(0, riser(.55, 110, 820), .6); S(.05, fuse(.5), .4)
    elif name == 'blast': S(0, steam(1.2), 1., 0, .3); S(0, boom(.8, 1.2), .75, 0, .3); S(0, impact(.5), .5)
    elif name == 'sizzle': S(0, sizzle(1.), .8, 0, .2); S(.05, splat(.5), .45)
    elif name == 'silk': S(0, zipp(500, 2900, .3), .5, 0, .3); S(.16, chirp(3300, 2), .06, 0, .5)
    elif name == 'stuck': S(0, boing(230), .85, 0, .2); S(0, splat(.6), .6); S(0, wood(.7), .6)
    elif name == 'wrap': [S(.09 * k, whoosh(.15, 900, 4600), .42, (-1) ** k * .25) for k in range(5)]
    elif name == 'reel': S(0, zipp(2800, 500, .45), .6, 0, .3); S(.1, growl(.5, 88), .3)
    elif name == 'crunch': S(0, crunch(), 1.); S(.03, splat(.5), .45)
    elif name == 'snap': S(0, click(1900, .07), .9); S(0, boing(420, .4), .4)
    elif name == 'egg': S(0, sweep(210, 90, .13) * env(int(.13 * SR), .004, 18), .9); S(.03, popup(150), .45); S(.02, splat(.25), .3)
    elif name == 'crackle': [S(.08 * k, click(1500 + 350 * k, .03), .5) for k in range(4)]
    elif name == 'hatch': S(0, wood(1.8), .7); S(0, splat(.4), .45); S(.04, chirp(2100 + 260 * (a[0] % 5), 3), .22, 0, .3); S(.02, bell(523.3 * 2 ** (min(6, a[0]) * 2 / 12), .7), .16, 0, .5)
    elif name == 'squish': S(0, splat(1.), 1.); S(0, sweep(160, 60, .2) * env(int(.2 * SR), .003, 14), .7)
    elif name == 'rattle': S(0, rattle_can(), .5)
    elif name == 'spray': S(0, hiss(1.3), .62, 0, .25); S(0, popup(900), .12)
    elif name == 'jam': S(0, hiss(.2), .5); S(.16, sweep(330, 70, .4) * env(int(.4 * SR), .01, 7), .6); S(.5, click(300, .08), .6)
    elif name == 'gassed': S(0, sweep(1100, 240, .34) * env(int(.34 * SR), .01, 6), .18); S(.34, wood(.6), .5)
    elif name == 'scratch': S(0, scratchy(.55), .55, .15, .5); S(.1, skitter(.4, 30), .4, -.2, .4)
    elif name == 'skitter': S(0, skitter(1.5, 60), .8, 0, .4); S(.2, growl(1., 70), .25, 0, .5)
    elif name == 'i_open': S(0, boom(1., .9), .9, 0, .5); S(0, creak(.6), .35, 0, .4); S(.06, splat(.6), .5); S(.1, skitter(1., 70), .6)
    elif name == 'capture': S(0, wood(1.3), .8); S(0, filt(noise(.18), 'band', [900, 5000]) * env(int(.18 * SR), .001, 26), .5)
    elif name == 'boom': S(0, boom(1., 1 + .1 * min(6, a[0])), 1., 0, .4); S(.02, splat(), .8); S(0, bell(523.3 * 2 ** (min(7, a[0]) * 2 / 12), .6), .22 if a[0] else 0, 0, .4)
    elif name == 'fuse': S(0, fuse(a[0]), .65)
    elif name == 'stomp': S(0, impact(.7), .9, 0, .2); S(0, crunch(), .7); S(0, splat(.5), .4)
    elif name == 'scream': S(0, scream(1.35), .62, 0, .5); S(0, impact(.5), .6)
    elif name == 'reach': S(0, whoosh(.26, 600, 5200), .75); S(0, bones(), .5)
    elif name == 'snatch': S(0, wood(1.1), .9); S(0, click(700, .07), .7)
    elif name == 'chomp': S(0, crunch(), 1.); S(.05, growl(.4, 66), .3); S(.42, popup(120), .35)
    elif name == 'bite': S(-.06, whoosh(.2, 900, 4200), .6); S(.1, splat(.7), .7); S(.12, click(420, .08), .7)
    elif name == 'turn': S(-.28, growl(.45, 92), .35); S(0, popup(240 + 60 * a[0]), .8); S(0, splat(.9), .75); S(.02, bell(392 * 2 ** (min(5, a[0]) * 3 / 12), .9), .25, 0, .5)
    elif name == 'promote': S(0, sting((146.8, 174.6, 220, 293.7), 1.3), .5, 0, .5); S(0, bell(587), .25)
    elif name == 'cure': [S(.07 * i, bell(880 + 220 * i, .5), .16, .2 * i - .2, .4) for i in range(3)]
    elif name == 'text': S(0, popup(300 + min(260, 30000 / a[0])), .2 if a[0] < 110 else .3); S(0, impact(.5), .4 if a[0] >= 150 else 0)
    elif name == 'hiss': S(0, hiss(1.0), .5, 0, .3); S(.05, filt(noise(.9), 'band', [3000, 9000]) * env(int(.9 * SR), .05, 3), .25, .2, .3)
    elif name == 'slither': S(0, hiss(1.3), .35, -.2, .4); S(.1, skitter(1.2, 16, 1100), .4, .2, .4)
    elif name == 'gurgle': [S(.07 * k, popup(150 + 45 * k), .3, (-1) ** k * .2) for k in range(6)]; S(0, sweep(240, 120, .5) * env(int(.5 * SR), .02, 5), .25)
    elif name == 'collapse': S(0, splat(.9), .8); S(0, sweep(320, 70, .45) * env(int(.45 * SR), .004, 8), .55); S(.05, wood(.7), .4)
    elif name == 'strike': S(0, whoosh(.18, 900, 5200), .85); S(.02, hiss(.25), .45)
    elif name == 'glide': S(0, whoosh(1.1, 200, 1600), .6, 0, .3); S(.15, wind(1.1), .35, 0, .3)
    elif name == 'shed': S(0, zipp(3000, 600, .35), .6, 0, .3); S(.05, splat(.5), .4); S(.3, popup(520), .45)
    elif name == 'regrow': [S(.08 * k, bell(660 + 220 * k, .5), .14, 0, .4) for k in range(3)]
    elif name == 'growl': S(0, growl(1.1, 58), .7, 0, .4); S(0, hiss(1.0), .4, 0, .3)
    elif name == 'hoodup': S(0, riser(.55, 80, 420), .4); S(.1, hiss(.5), .35)
    elif name == 'gulp': S(0, sweep(230, 70, .22) * env(int(.22 * SR), .003, 12), .9); S(.03, splat(.4), .4)
    elif name == 'squeak': S(0, chirp(2600, 3), .3); S(.02, popup(900), .2)
    elif name == 'maul': S(0, crunch(), .9); S(0, growl(.35, 110), .4); [S(.05 * k, whoosh(.1, 1200, 5200), .3, (-1) ** k * .3) for k in range(3)]
    elif name == 'roar': S(0, growl(1.6, 48), 1., 0, .5); S(0, growl(1.4, 96), .45, 0, .5); S(.05, filt(noise(1.4), 'band', [150, 1400]) * env(int(1.4 * SR), .08, 2.2), .45, 0, .4)
    elif name == 'howl': S(0, sweep(420, 760, 1.1, .5) * env(int(1.1 * SR), .15, 1.6), .32, -.3, .7); S(.15, sweep(380, 700, 1.0, .5) * env(int(1. * SR), .15, 1.8), .25, .3, .7)
    elif name == 'pounce': S(0, whoosh(.35, 400, 3000), .7); S(.3, impact(.7), .7); S(.3, growl(.4, 110), .35)
    elif name == 'sprint': S(0, whoosh(.22, 700, 5200), .8); [S(.03 * k, click(260, .03), .35) for k in range(4)]
    elif name == 'flap': [S(.12 * k, filt(noise(.1), 'band', [300, 1800]) * env(int(.1 * SR), .01, 18), .55, (-1) ** k * .2) for k in range(4)]
    elif name == 'screech': S(0, sweep(2600, 1700, .55, .6) * env(int(.55 * SR), .02, 4), .22, 0, .4); S(0, sweep(3100, 2000, .5, .6) * env(int(.5 * SR), .02, 4), .12, 0, .4)
    elif name == 'drop': S(0, sweep(1400, 300, .3, .7) * env(int(.3 * SR), .01, 5), .3)
    elif name == 'thud': S(0, boom(.9, 1.), .9, 0, .4); S(.02, splat(.8), .6)
    elif name == 'swipe': [S(.05 * k, whoosh(.16, 900, 6000), .55, (-1) ** k * .3) for k in range(3)]; S(.08, impact(.6), .6)
    elif name == 'quills': [S(.04 * k, click(2400 + 300 * k, .03), .4, (-1) ** k * .3) for k in range(5)]; S(.05, popup(700), .3)
    elif name == 'whoosh': S(0, whoosh(.4), .5)
    elif name == 'powerturn': S(0, sting((110, 130.8, 164.8, 220), 1.6), .45, 0, .7); S(0, bell(1318.5, 1.4), .14, .3, .9); S(.1, wind(1.6), .3, 0, .5)
    elif name == 'transform': S(0, riser(.45, 70, 520), .5); S(.3, growl(.9, 64), .7, 0, .4); S(.35, impact(.8), .6, 0, .4); S(.4, sweep(420, 760, 1.0, .5) * env(int(1. * SR), .15, 1.8), .18, .2, .7)
    elif name == 'freeze': S(0, bell(2349, .7), .16, .3, .6); S(0, chirp(3600, 2), .12, 0, .5); S(.02, click(2600, .05), .4)
    elif name == 'burn': S(0, sizzle(1.2), .9, 0, .2); S(.05, scream(1.1), .32, 0, .5); S(0, impact(.6), .5)
    elif name == 'shine': S(0, bell(2637, 1.), .2, -.2, .8); S(.08, bell(3136, 1.), .16, .2, .8); S(.16, bell(3951, 1.), .12, 0, .8)
    elif name == 'error': [S(.3 * k, (sweep(200, 196, .24) + .5 * sweep(400, 392, .24)) * env(int(.24 * SR), .004, 4), .42) for k in range(2)]; S(.6, popup(160), .3)
    elif name == 'pop': S(0, popup(400), .42)
    elif name == 'tick': S(0, click(300, .06), .3)
    elif name == 'button': S(-.72, whoosh(.45), .45); S(0, click(220, .16), 1.4); S(0, impact(.7), .75, 0, .3)
    elif name == 'ghost': S(0, bell(1568, 1.5), .2, 0, .9); S(.17, bell(2093, 1.5), .15, .2, .9)
    elif name == 'wind': S(0, wind(2.3), .6, 0, .3)
    elif name == 'check': S(0, sting(), .45, 0, .4)
    elif name == 'appear': [S(.05 * k, popup(300 + 40 * k), .18) for k in range(5)]
    elif name == 'cut': S(-.16, whoosh(.4), .5)
    elif name == 'drop_fall': S(0, popup(700), .4)
    elif name == 'drop_hit': S(0, impact(), .8, 0, .5); S(0, splat(), .7); S(0, bell(1320), .2, 0, .8)
    elif name == 'i_teeth': S(-.4, growl(.8, 85), .5, 0, .4); S(0, impact(), .7, 0, .4)
    elif name == 'i_swell': S(0, fuse(.36), .7)
    elif name == 'i_burst': S(0, boom(1.1), 1., 0, .4); S(.02, splat(), .8)
    elif name == 'i_hit': S(0, wood(), .9); S(0, crunch(), .5)
    elif name == 'i_land': S(0, impact(), .9, 0, .3); S(.05, neigh(.8), .22, 0, .4)
    elif name == 'i_scream': S(0, scream(1.7), .6, 0, .5)
    elif name == 'i_reach': S(0, whoosh(.3, 500, 5200), .8); S(0, bones(), .5)
    elif name == 'i_snatch': S(0, wood(), .9); S(.02, splat(.5), .4)
    elif name == 'i_chomp': S(0, crunch(), 1.); S(.35, growl(.4, 60), .4)
    elif name == 'i_creak': S(0, creak(1.4), .32, .2, .9); [S(.2 + .75 * k, heart(), .7) for k in range(5)]
    elif name == 'i_move': S(0, impact(.8), .7, -.2, .9)
    elif name == 'i_eye': S(0, sting((73.4, 77.8, 110, 155.6), 1.4), .8, 0, .8); S(.2, growl(1., 62), .55, 0, .6)
    elif name == 'i_rattle': [S(.13 * k, click(700, .05), .35, (-1) ** k * .3) for k in range(5)]
    elif name == 'stamp': S(0, impact(), 1., .2, .4); S(0, wood(), 1.)
    elif name == 'impact': S(0, impact(.9), .8, 0, .5)
    elif name == 'wipe': S(-.42, whoosh(.85, 160, 1400), .75); S(-.3, splat(), .5); S(.12, splat(), .45)
    elif name == 'monsters': [S(.09 * k, popup(300 + 60 * k), .45, -.6 + .15 * k) for k in range(4)]; S(0, growl(.8, 80), .5, -.3, .3)
    elif name == 'ding': S(0, click(1500, .06), .7); S(.02, bell(1568, .9), .24, 0, .3)
    elif name == 'reveal':
        S(0, boom(1.1, .8), .9, 0, .6); S(.03, splat(), .8)
        n = a[0]
        if n == 1: S(.1, sweep(420, 760, 1.1, .5) * env(int(1.1 * SR), .15, 1.6), .4, .2, .7); S(.4, growl(.7, 100), .4, .3, .4)
        elif n == 2: S(0, whoosh(.3, 600, 5200), .8); S(.2, impact(.8), .8, .3, .3); S(.25, growl(.4, 140), .4, .3, .3)
        elif n == 3: S(0, sweep(380, 820, 1.4, .5) * env(int(1.4 * SR), .2, 1.2), .4, -.2, .8); S(.2, sweep(340, 760, 1.3, .5) * env(int(1.3 * SR), .2, 1.3), .3, .2, .8)
        elif n == 4: S(.1, growl(1.0, 60), .6, .3, .5); S(.4, crunch(), .8); S(.6, crunch(), .7)
        elif n == 5: S(.15, growl(1.4, 52), .7, .3, .6); [S(.4 + .05 * k, whoosh(.16, 900, 6000), .5, (-1) ** k * .3) for k in range(3)]; S(.3, sting((73.4, 110, 155.6), 1.6), .45, .2, .7)
        elif n == 6: S(.1, sting((146.8, 220, 293.7), 1.8), .6, 0, .7); S(.5, growl(1., 60), .4, 0, .6)
        else: S(.3, growl(.9, 70), .45, .3, .4)
    else: print('no sound for', name)


# -------------------------------------------------------------- music
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)


def kick(): return sweep(130, 44, .26, .35) * env(int(.26 * SR), .002, 13)
def snap(): return filt(noise(.16), 'band', [1300, 4200]) * env(int(.16 * SR), .001, 30)
def hat(o=False): return filt(noise(.12 if o else .05), 'high', 7500) * env(int((.12 if o else .05) * SR), .001, 28 if o else 75)


def pluck(m, kind, d=.36):
    t = tt(d)
    f = NOTE(m)
    if kind == 'pizz': x = sum(np.sin(2 * np.pi * f * k * t) / k * np.exp(-t * (7 + 5 * k)) for k in range(1, 7)) * .5
    elif kind == 'twang': x = filt(2 * ((f * t) % 1) - 1, 'low', 2100) * np.exp(-t * 9) * .55
    elif kind == 'glass': x = (np.sin(2 * np.pi * f * 2 * t) + .4 * np.sin(2 * np.pi * f * 5.4 * t)) * np.exp(-t * 8) * .42
    elif kind == 'bone': x = (np.sin(2 * np.pi * f * 2 * t) + .6 * np.sin(2 * np.pi * f * 7.8 * t) * np.exp(-t * 40)) * np.exp(-t * 22) * .7
    else: x = np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 10) * .26
    return x * np.minimum(1, t / .002)


def bass(m, d):
    t = tt(d)
    f = NOTE(m)
    x = filt(2 * ((f * t) % 1) - 1, 'low', 420) * .8 + np.sin(2 * np.pi * f * t) * .8
    return x * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .03) * np.exp(-t * 1.6) * .6


def brass(ms, d):
    t = tt(d)
    x = sum((2 * ((NOTE(m) * a * t) % 1) - 1) for m in ms for a in (1, 1.006))
    return filt(x, 'low', 1300) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .08) * np.exp(-t * 2.4) * .11


def pad(ms, d):
    t = tt(d)
    x = sum((2 * ((NOTE(m) * a * t + p) % 1) - 1) for m in ms for a, p in ((1, 0), (1.004, .3), (.996, .7)))
    return filt(x, 'low', 620) * np.minimum(1, t / .8) * np.minimum(1, (d - t) / .8) * .045


KK, SN, H1, H2 = kick(), snap(), hat(), hat(True)
CACHE = {}


def cached(f, *a):
    k = (f.__name__, a)
    if k not in CACHE: CACHE[k] = f(*a).astype(np.float32)
    return CACHE[k]


# per stage: tempo, chord roots, melody, pluck sound
SONG = {0: (118, (36, 36, 43, 41), (60, 63, 67, 66, 72, 67, 63, 58), 'bone'),
        1: (118, (36, 36, 43, 41), (60, 63, 67, 66, 72, 67, 63, 58), 'bone'),
        2: (128, (38, 41, 36, 43), (62, 69, 65, 74, 72, 69, 67, 64), 'twang'),
        3: (112, (40, 36, 38, 35), (64, 71, 67, 66, 64, 59, 62, 63), 'pizz'),
        4: (102, (33, 33, 36, 32), (57, 64, 60, 69, 68, 64, 60, 56), 'glass'),
        5: (110, (43, 39, 36, 38), (67, 70, 74, 72, 75, 74, 70, 66), 'pizz'),
        6: (132, (40, 36, 43, 38), (64, 67, 71, 76, 74, 71, 67, 66), 'lead')}


def section(t0, t1, song, lv, shift=0):
    bpm, roots, line, voice = SONG[song]
    q = 60 / bpm
    bar = q * 4
    r2 = np.random.RandomState(int(t0 * 10) % 9973)
    for b in range(int(np.ceil((t1 - t0) / bar))):
        r = roots[b % 4] + shift
        fill = b % 8 == 7
        # every other group of four bars drops a layer so long games don't feel like one loop
        thin = (b // 4) % 3 == 2 and not lv.get('busy')
        for s in range(16):
            t = t0 + b * bar + s * q / 4
            if t >= t1 - .02: break
            sw = .012 if s % 2 else 0
            if lv.get('kick') and s in ((0, 6, 8, 14) if lv.get('busy') else (0, 7, 8)) and not (thin and s == 7): put(mus, t, KK, .85 * lv['kick'])
            if lv.get('snap') and (s in (4, 12) or (fill and s in (14, 15))): put(mus, t, SN, .5 * lv['snap'], .1, .25)
            if lv.get('hat') and (s % 2 == 0 or lv.get('busy')) and not thin: put(mus, t + sw, H2 if s == 14 else H1, .16 * lv['hat'] * (1.2 if s % 4 == 2 else .8), .25)
            if lv.get('pizz') and s % 2 == 0 and r2.uniform() < .86:
                m = line[(s // 2 + (b % 4) * 3) % 8] + (r - roots[0]) % 12 * (1 if b % 4 > 1 else 0) - (12 if (r - roots[0]) % 12 > 6 and b % 4 > 1 else 0)
                put(mus, t + sw, cached(pluck, m, voice), .42 * lv['pizz'], -.25 if s % 4 else .25, .35)
            if lv.get('bass') and s in (0, 3, 6, 10, 12): put(mus, t, cached(bass, r + (12 if s == 10 else 0), round(q * .7, 3)), .8 * lv['bass'])
            if lv.get('brass') and s in (0, 6): put(mus, t, cached(brass, (r + 12, r + 19, r + 24), round(q * 1.1, 3)), .9 * lv['brass'], 0, .3)
        if lv.get('pad') and t0 + b * bar < t1:
            put(mus, t0 + b * bar, pad((r + 12, r + 15, r + 19), min(bar, t1 - t0 - b * bar) + .4), lv['pad'], 0, .4)


def music():
    for sid, a, z in RD.BOUNDS:
        n = int(sid[-1]) if sid[-1].isdigit() else 0
        if sid == 'intro':
            k = lambda x: RD.K('intro', x)
            put(mus, .2, pad((33, 40, 45), k('normal') + .2), 1.3, 0, .8)          # the hook: a low, cold drone
            put(mus, k('normal'), pad((36, 43, 46), k('change') - k('normal') + .3), 1.8, 0, .6)   # the box opens, the eyes
            section(k('change'), k('so') - .25, 0, dict(kick=1, snap=.9, hat=.9, pizz=.9, bass=1, busy=1))
            section(k('so'), k('but') - .2, 0, dict(kick=1, snap=.9, hat=.9, pizz=.8, bass=1, brass=.8, busy=1))
            put(mus, k('but'), pad((36, 37, 43), z - k('but') + .2), 1.6, 0, .6)
        elif sid == 'rules': section(a + .1, z - .3, 0, dict(pizz=1, bass=.75, snap=.6, hat=.4))
        elif sid == 'cta': section(a + .1, z - .2, 0, dict(kick=.7, pizz=1, bass=.8, snap=.8, hat=.6))
        elif sid == 'outro': section(a + .1, TOTAL - .6, 6, dict(kick=.9, pizz=.9, bass=.9, snap=.9, hat=.8, brass=.5))
        elif sid == 'card6':
            put(mus, a, pad((40, 47, 52), max(1.8, z - a)), 1.8, 0, .6)
            section(RD.K('card6', 'name'), RD.K('card6', 'silver') - .2, 6, dict(kick=1, brass=1, bass=1, snap=.8))
        elif sid.startswith('card'): put(mus, a, pad((38, 39, 45), max(1.8, z - a + .2)), 2., 0, .6)
        elif sid.startswith('pow'): section(a + .15, z - .2, n, dict(kick=.5, snap=.7, hat=.6, pizz=.95, bass=.8))
        elif sid.startswith('rep'):
            won = RD.GAMES[n].g['won']
            section(a + .35, z - .25, n, dict(kick=.8, brass=.7, hat=.6, pizz=.9, bass=.8, snap=.8) if won else dict(pizz=.85, bass=.7, snap=.5))
        elif sid.startswith('game'):
            G = RD.GAMES[n]
            start = (G.planend or a) + .15
            if G.plan: section(a + .1, start - .2, n, dict(pizz=.7, hat=.4))
            dang = [t for t, v in G.danger if v > 0]
            cuts = [start] + dang[:1] + [z - .1]
            section(cuts[0], cuts[1] - .05, n, dict(kick=.9, snap=.85, hat=.85, pizz=.95, bass=.95, brass=.45 if n == 6 else 0, busy=1 if n == 6 else 0))
            if dang: section(cuts[1], cuts[2], n, dict(kick=1, snap=.8, hat=1, pizz=.5, bass=1.05, brass=1, pad=.8, busy=1), 0 if n < 5 else 2)
            for t in dang[:1]:
                for q in range(6): put(sfx, t + q * .72, heart(), .55)


def mute_curve():
    """music drops out between {mute:1} and {mute:0}"""
    g = np.ones(N, np.float32)
    ev = sorted((t, m) for ms in RD.MARKS.values() for t, m in ms if m.startswith('mute:'))
    on = None
    for t, m in ev:
        if m == 'mute:1': on = t
        elif on is not None:
            a, b = int(on * SR), int(t * SR)
            f = int(.09 * SR)
            g[a:b] = 0
            g[max(0, a - f):a] = np.minimum(g[max(0, a - f):a], np.linspace(1, 0, f)[-len(g[max(0, a - f):a]):])
            on = None
    if on is not None:                       # no end: silent until the video is over
        k0, f = int(on * SR), int(.3 * SR)
        g[k0:] = 0
        g[k0 - f:k0] = np.minimum(g[k0 - f:k0], np.linspace(1, 0, f))
    return g


if __name__ == '__main__':
    for x in RD.SFX: play(*x)
    print(len(RD.SFX), 'sound cues placed')
    music()
    ir_t = tt(1.5)
    ir = np.stack([filt(rng.uniform(-1, 1, len(ir_t)), 'band', [250, 6000]) * np.exp(-ir_t * 4.2) for _ in range(2)], 1)
    ir /= np.sqrt((ir ** 2).sum(0))
    ir = ir.astype(np.float32)
    wet = np.stack([oaconvolve(send[:, i], ir[:, i])[:len(send)].astype(np.float32) for i in range(2)], 1) * .55
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voice/voice_full.wav', '-af',
                    'highpass=f=75,acompressor=threshold=-22dB:ratio=3:attack=4:release=90:makeup=2,equalizer=f=3400:t=q:w=1.1:g=1.5,equalizer=f=220:t=q:w=1:g=-1',
                    '-ar', str(SR), '-ac', '1', 'voice/voice_proc.wav'], check=True)
    w = wave.open('voice/voice_proc.wav')
    v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    v = np.pad(v, (0, max(0, N - len(v))))[:N]
    act = v[np.abs(v) > .02]
    v *= .17 / np.sqrt((act ** 2).mean())
    k = int(.18 * SR)
    win = (np.hanning(k) / np.hanning(k).sum()).astype(np.float32)
    e = oaconvolve(np.abs(v), win, 'same').astype(np.float32)
    act2 = np.clip(e / .05, 0, 1)
    m = mus[:N] * (.062 / np.sqrt((mus[:N] ** 2).mean())) * mute_curve()[:, None]
    s = sfx[:N] + wet[:N]
    mix = v[:, None] * 1.05 + m * (1 - .5 * act2)[:, None] + s * .34 * (1 - .22 * act2)[:, None]
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    fo = int(.8 * SR)
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mix = mix / np.abs(mix).max() * .95
    os.makedirs('out', exist_ok=True)
    o = wave.open('out/mix_raw.wav', 'wb')
    o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((mix * 32767).astype(np.int16).tobytes())
    o.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=192000,alimiter=limit=0.794:attack=2:release=60:level=disabled,aresample=48000', '-ar', '48000', '-c:a', 'pcm_s16le', 'out/mix.wav'], check=True)
    print('mix done', round(N / SR, 1), 's')
