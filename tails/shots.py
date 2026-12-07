"""Shots for: Tails Can't Lie 🦊  (one @shot per narration beat; start times from voice/lines.json + vo.words.json)
Town: canal preset. Pip's house west (front x=-8.75, y=0), school east (front x=+9, y=0), old stone bridge y in (-1.5, 1.5).
The bridge breaks at x=-2.2 (extra.py: brk_L / brk_R halves, crack_* groups on the south face)."""
import math
from direct import *

RAIL_Y = -1.38
EDGE_Z = 0.18          # top of the canal stone edge (x = +-4.5 .. +-5.3)


def wag(t, k=1.0):
    return {"wag": 40 * k * math.sin(t * 16)}


def rail_z(x):
    return deck_z(x) + 0.725


def kid_walk(n, t, dur, a, b, face="happy", **kw):
    return walk_to(t, dur, a, b, face, zfn=lambda x: deck_z(x) if abs(x) < 6 else 0.0, **kw)


# ---------------------------------------------------------------- 1 the rule
@shot(0.0, "rule", focus=["k0"])
def s01(S):
    S.mood = "day"
    S.anim("k0", lambda u, t: merge(stand((-6.5, -20.0, 0), 165, "cheeky", t), talk(t), wag(t)))
    S.anim("k1", lambda u, t: stand((-6.2, -21.5, 0), -15, "smug", t, aLf=60, aRf=60, aLs=-30, aRs=-30))
    camlerp(S, (-4.4, -22.9, 1.15), (-4.6, -22.6, 1.1), (-6.4, -20.4, 0.85), (-6.4, -20.5, 0.95), 28, 4)


@shot(2.86, "everyone", focus=[])
def s02(S):
    S.mood = "day"
    walkers = [("k2", -14), ("a0", -12), ("k3", -10), ("a3", -8), ("k5", -6), ("a4", -4)]
    for i, (n, y0) in enumerate(walkers):
        x = -6.0 if i % 2 else -7.0
        S.anim(n, (lambda n, x, y0, i: lambda u, t: merge(walk_to(t, 1.5, (x, y0, 0), (x, y0 + 2.2, 0), "happy"), wag(t + i, 0.25)))(n, x, y0, i))
    camlerp(S, (-1.6, -17.5, 4.6), (-1.8, -15.0, 4.0), (-6.6, -9.0, 0.6), (-6.6, -7.5, 0.8), 24, 8)


# ---------------------------------------------------------------- 3 sick kid (bedroom)
@shot(4.38, "sick", focus=["sam", "mom"])
def s03(S):
    S.inroom("bedroom"); S.mood = "day"
    S.anim("sam", lambda u, t: merge(sit((2.0, 1.35, 0), -90, "sad", t, seat_h=0.64), {"aRf": 70 + 8 * math.sin(t * 9)}, wag(t)))
    S.anim("mom", lambda u, t: stand((0.55, 1.35, 0), 90, "smug", t, aLf=65, aRf=65, aLs=-35, aRs=-35))
    camlerp(S, (0.9, -2.4, 1.35), (1.1, -1.9, 1.3), (1.3, 1.4, 0.95), (1.4, 1.4, 0.95), 24, 5)


# ---------------------------------------------------------------- 4 homework (classroom)
@shot(7.62, "homework", focus=["teacher", "rex"])
def s04(S):
    S.inroom("classroom"); S.mood = "day"
    S.anim("rex", lambda u, t: merge(stand((-0.5, 2.15, 0), 90, "cheeky", t), talk(t), wag(t)))
    S.anim("teacher", lambda u, t: merge(stand((1.0, 2.15, 0), -90, "smug", t), point("R", -20)))
    camlerp(S, (0.25, -2.3, 1.45), (0.25, -1.7, 1.4), (0.25, 2.0, 1.15), (0.25, 2.0, 1.2), 24, 5)


# ---------------------------------------------------------------- 5-6 grandma and the cake
@shot(10.38, "cake", focus=["gran", "baker"])
def s05(S):
    S.mood = "day"; S.show("bakery", "gran_cake")
    S.anim("gran", lambda u, t: merge(stand((6.55, -22.2, 0), 90, "happy", t), talk(t), {"aRf": 55}))
    S.anim("baker", lambda u, t: stand((8.35, -22.0, 0), -90, "happy", t))
    camlerp(S, (5.9, -25.6, 1.5), (6.1, -25.0, 1.45), (7.3, -22.1, 1.25), (7.3, -22.1, 1.25), 26, 5)


@shot(12.62, "cake_wag", focus=["gran"])
def s06(S):
    S.mood = "day"; S.show("bakery", "gran_cake")
    S.anim("gran", lambda u, t: merge(stand((6.55, -22.2, 0), 90, "joy", t), talk(t), {"aRf": 55}, wag(t, 1.4)))
    S.anim("baker", lambda u, t: stand((8.35, -22.0, 0), -90, "laugh", t, aLf=60, aRf=60, aLs=-30, aRs=-30))
    camlerp(S, (5.0, -23.9, 0.75), (5.2, -23.7, 0.8), (6.4, -22.0, 0.75), (6.6, -22.0, 0.85), 30, 3.5)


# ---------------------------------------------------------------- 7 still tail = truth
@shot(14.16, "truth", focus=["a5", "k4"])
def s07(S):
    S.mood = "day"
    S.anim("a5", lambda u, t: merge(stand((-6.5, -10.0, 0), 180, "happy", t), talk(t)))
    S.anim("k4", lambda u, t: stand((-6.5, -8.6, 0), 0, "happy", t, hnod=6 * math.sin(t * 5)))
    camlerp(S, (-3.0, -10.6, 1.55), (-3.1, -10.3, 1.5), (-6.5, -9.3, 1.15), (-6.5, -9.3, 1.15), 26, 4)


# ---------------------------------------------------------------- 8-10 Pip, no tail
PIP_HOME = (-6.3, 0.0, 0)


@shot(16.24, "pip_name", focus=["hero"])
def s08(S):
    S.mood = "day"
    S.anim("hero", lambda u, t: merge(stand(PIP_HOME, 5, "joy", t), wave(t)))
    camlerp(S, (-6.6, -3.4, 1.45), (-6.55, -3.0, 1.42), head_pos(PIP_HOME), head_pos(PIP_HOME), 32, 3.2)


@shot(17.74, "no_tail", focus=["hero"])
def s09(S):
    S.mood = "day"
    S.anim("hero", lambda u, t: stand(PIP_HOME, 70, "sad", t, twist=-35, hyaw=-55, aLs=20, aRs=20))
    camlerp(S, (-8.0, 1.0, 1.15), (-7.9, 0.8, 1.05), (-6.3, 0.0, 0.85), (-6.3, 0.0, 0.8), 30, 3.5)


@shot(19.66, "not_little", focus=["hero"])
def s10(S):
    S.mood = "day"
    S.anim("hero", lambda u, t: stand(PIP_HOME, 70, "sad", t, aLs=35 + 10 * math.sin(t * 3), aRs=35 + 10 * math.sin(t * 3), hnod=-10))
    camlerp(S, (-7.6, -1.5, 0.75), (-7.4, -1.3, 0.8), (-6.3, 0.0, 0.8), (-6.3, 0.0, 0.9), 36, 3)


# ---------------------------------------------------------------- 11-12 kids peek
@shot(21.0, "peek", focus=["hero", "rex", "mia"])
def s11(S):
    S.mood = "day"
    S.anim("hero", lambda u, t: stand((-6.5, -6.0, 0), 0, "worried", t))
    S.anim("rex", lambda u, t: stand((-5.75, -5.2, 0), -130, "cheeky", t, lean=22, side=-12))
    S.anim("mia", lambda u, t: stand((-7.25, -5.2, 0), 130, "laugh", t, lean=22, side=12))
    camlerp(S, (-6.5, -9.6, 1.35), (-6.5, -9.0, 1.3), (-6.5, -5.6, 1.05), (-6.5, -5.6, 1.1), 28, 4)


@shot(23.38, "nobody_believes", focus=["hero"])
def s12(S):
    S.mood = "day"
    S.anim("hero", lambda u, t: stand((-6.5, -6.0, 0), 10, "sad", t, hnod=-8))
    S.anim("rex", lambda u, t: walk_to(t, 2.3, (-5.9, -5.0, 0), (-5.6, -1.6, 0), "laugh"))
    S.anim("mia", lambda u, t: walk_to(t, 2.3, (-7.1, -5.0, 0), (-7.0, -1.8, 0), "laugh"))
    camlerp(S, (-5.7, -8.1, 1.35), (-5.9, -7.6, 1.3), head_pos((-6.5, -6.0, 0)), head_pos((-6.5, -6.0, 0)), 38, 3)


# ---------------------------------------------------------------- 13-14 the baker's keys
@shot(25.66, "keys", focus=["hero", "baker"])
def s13(S):
    S.mood = "day"; S.show("bakery", "pip_keys")
    S.anim("hero", lambda u, t: merge(stand((6.4, -22.3, 0), 80, "joy", t), {"aRf": 110 + 5 * math.sin(t * 6)}))
    S.anim("baker", lambda u, t: stand((8.35, -22.0, 0), -90, "shock", t))
    camlerp(S, (5.3, -25.6, 1.4), (5.6, -25.1, 1.4), (7.2, -22.2, 1.35), (7.2, -22.2, 1.35), 26, 5)


@shot(27.56, "stole", focus=["baker"])
def s14(S):
    S.mood = "day"; S.show("bakery", "pip_keys")
    S.anim("hero", lambda u, t: stand((6.4, -22.3, 0), 80, "shock", t, aRf=60))
    S.anim("baker", lambda u, t: merge(stand((8.35, -22.0, 0), -100, "angry", t), point("R", 5), talk(t)))
    camlerp(S, (5.1, -24.7, 1.6), (5.25, -24.4, 1.6), (7.4, -22.1, 1.4), (7.4, -22.1, 1.4), 28, 3.5)


# ---------------------------------------------------------------- 15-17 Juno arrives
@shot(28.62, "new_girl", focus=["juno"])
def s15(S):
    S.mood = "day"
    S.anim("juno", lambda u, t: walk_to(t, 2.1, (-6.5, -16.5, 0), (-6.5, -11.0, 0), "happy"))
    S.anim("k5", lambda u, t: stand((-5.2, -8.4, 0), heading(-1.3, -4), "shock", t))
    S.anim("k3", lambda u, t: stand((-7.8, -8.0, 0), heading(1.3, -4), "blush", t))
    camlerp(S, (-6.0, -6.0, 0.55), (-6.0, -6.6, 0.6), (-6.5, -12.0, 1.3), (-6.5, -11.5, 1.2), 30, 4)


JUNO_ST = (-6.5, -10.0, 0)


@shot(30.76, "juno_name", focus=["juno"])
def s16(S):
    S.mood = "day"
    S.anim("juno", lambda u, t: stand(JUNO_ST, 180, "happy", t, hroll=6 * math.sin(t * 1.5)))
    camlerp(S, (-6.2, -8.2, 1.4), (-6.25, -8.45, 1.38), head_pos(JUNO_ST), head_pos(JUNO_ST), 40, 2.8)


@shot(32.12, "fluffy_tail", focus=["juno"])
def s17(S):
    S.mood = "day"
    S.anim("juno", lambda u, t: stand(JUNO_ST, 180, "happy", t))
    S.anim("hero", lambda u, t: stand((-5.7, -8.7, 0), -40, "love", t))
    camlerp(S, (-7.7, -12.4, 0.95), (-7.6, -12.2, 0.95), (-6.2, -9.5, 0.9), (-6.2, -9.4, 0.95), 24, 3.5)


# ---------------------------------------------------------------- 18-22 classroom
PIP_DESK = (0.0, 1.45, 0)
JUNO_DESK = (1.8, 1.45, 0)


def pip_sit(face, t, **kw):
    return sit(PIP_DESK, 0, face, t, **kw)


@shot(34.66, "sat_next", focus=["hero", "juno"])
def s18(S):
    S.inroom("classroom"); S.mood = "day"
    S.anim("hero", lambda u, t: pip_sit("blush", t, hyaw=25))
    S.anim("juno", lambda u, t: walk_to(t, 0.7, (2.5, 1.45, 0), JUNO_DESK, "happy") if t < 0.7 else sit(JUNO_DESK, 0, "happy", t, hyaw=-20))
    camlerp(S, (1.0, -2.6, 1.55), (1.0, -2.1, 1.45), (1.0, 1.4, 0.95), (1.0, 1.4, 0.95), 22, 5)


@shot(36.34, "wheres_tail", focus=["juno"])
def s19(S):
    S.inroom("classroom"); S.mood = "day"
    S.anim("hero", lambda u, t: pip_sit("worried", t, hyaw=25))
    S.anim("juno", lambda u, t: merge(sit(JUNO_DESK, -30, "lookside", t, lean=18, side=-10), talk(t)))
    camlerp(S, (2.3, -0.9, 1.3), (2.2, -0.75, 1.28), (1.6, 1.45, 1.0), (1.6, 1.45, 1.0), 34, 3)


@shot(38.64, "born_without", focus=["hero"])
def s20(S):
    S.inroom("classroom"); S.mood = "day"
    S.anim("hero", lambda u, t: merge(pip_sit("sad", t, hyaw=30), talk(t)))
    S.anim("juno", lambda u, t: sit(JUNO_DESK, -30, "neutral", t))
    camlerp(S, (-0.5, -0.85, 1.3), (-0.45, -0.7, 1.28), (0.1, 1.45, 1.0), (0.1, 1.45, 1.0), 36, 3)


@shot(41.0, "believe_you", focus=["juno"])
def s21(S):
    S.inroom("classroom"); S.mood = "day"
    S.anim("hero", lambda u, t: pip_sit("shock", t, hyaw=30))
    S.anim("juno", lambda u, t: merge(sit(JUNO_DESK, -30, "happy", t), talk(t)))
    camlerp(S, (1.2, -0.8, 1.28), (1.25, -0.65, 1.26), (1.75, 1.45, 1.0), (1.75, 1.45, 1.0), 38, 2.8)


@shot(42.78, "tail_still", focus=["juno"])
def s22(S):
    S.inroom("classroom"); S.mood = "day"
    S.anim("hero", lambda u, t: pip_sit("joy", t, hyaw=30))
    S.anim("juno", lambda u, t: stand((0.95, 0.2, 0), heading(-0.95, 1.25), "happy", t))
    camlerp(S, (2.2, -1.7, 1.05), (2.1, -1.55, 1.0), (0.9, 0.45, 0.75), (0.9, 0.45, 0.75), 28, 3.5)


# ---------------------------------------------------------------- 23-27 by the canal at sunset (crack set-up)
PIP_SEAT = (-4.85, -2.55, 0)
JUNO_SEAT = (-4.85, -3.4, 0)


def seat(loc, face, t, **kw):
    return sit(loc, 90, face, t, seat_h=EDGE_Z + 0.02, **kw)


@shot(44.72, "under_bridge", focus=["hero", "juno"])
def s23(S):
    S.mood = "rise"
    S.anim("hero", lambda u, t: seat(PIP_SEAT, "happy", t, hyaw=-20))
    S.anim("juno", lambda u, t: seat(JUNO_SEAT, "happy", t, hyaw=20))
    camlerp(S, (-2.3, -6.4, 0.9), (-2.5, -5.8, 0.95), (-4.6, -2.6, 0.55), (-4.5, -2.4, 0.6), 24, 5)


PIP_UP = (-4.75, -2.2, EDGE_Z)


@shot(47.92, "show_crack", focus=["hero"])
def s24(S):
    S.mood = "rise"; S.show("crack_s")
    S.anim("hero", lambda u, t: stand(PIP_UP, heading(1, 0.6), "determined", t, aRf=130, aRs=10))
    S.anim("juno", lambda u, t: seat(JUNO_SEAT, "lookup", t, hyaw=-30))
    camlerp(S, (-2.9, -5.2, 1.2), (-2.9, -4.9, 1.15), (-4.3, -2.0, 1.0), (-4.2, -1.95, 0.95), 22, 4)


@shot(50.52, "nobody_crack", focus=["hero"])
def s25(S):
    S.mood = "rise"; S.show("crack_s")
    S.anim("hero", lambda u, t: merge(stand(PIP_UP, heading(0.5, -1), "sad", t), talk(t)))
    S.anim("juno", lambda u, t: seat(JUNO_SEAT, "worried", t, hyaw=-60))
    camlerp(S, (-3.3, -4.2, 1.45), (-3.45, -4.0, 1.45), head_pos(PIP_UP), head_pos(PIP_UP), 34, 3)


@shot(53.02, "always_believe", focus=["juno"])
def s26(S):
    S.mood = "rise"
    S.anim("hero", lambda u, t: stand(PIP_UP, heading(0, -1), "blush", t))
    S.anim("juno", lambda u, t: merge(seat(JUNO_SEAT, "happy", t, hyaw=-55, hnod=-12), talk(t)))
    camlerp(S, (-3.4, -4.6, 0.95), (-3.55, -4.45, 0.95), (-4.85, -3.4, 0.82), (-4.85, -3.4, 0.82), 36, 3)


@shot(55.6, "tail_stays", focus=["juno"])
def s27(S):
    S.mood = "rise"
    S.anim("hero", lambda u, t: seat(PIP_SEAT, "love", t, hyaw=-30))
    S.anim("juno", lambda u, t: seat(JUNO_SEAT, "happy", t, hyaw=30))
    camlerp(S, (-6.7, -5.4, 0.95), (-6.6, -5.2, 0.95), (-5.0, -3.1, 0.5), (-5.0, -3.0, 0.55), 28, 3.5)


# ---------------------------------------------------------------- 28-32 the storm
@shot(56.86, "storm", focus=[])
def s28(S):
    S.mood = "storm"; S.flashes = [0.5, 1.6]
    camlerp(S, (0.0, -44.0, 15.0), (0.0, -34.0, 11.0), (0.0, -6.0, 1.5), (0.0, -2.0, 1.5), 22, 12, ez=False)


@shot(58.98, "worst", focus=["a0"])
def s29(S):
    S.mood = "storm"; S.flashes = [1.2]
    S.anim("a0", lambda u, t: merge(walk_to(t, 2.0, (-6.2, -13.5, 0), (-6.2, -11.8, 0), "scared", 0.6), {"lean": 24, "aLf": 120, "aRf": 120}))
    S.anim("a2", lambda u, t: merge(walk_to(t, 2.0, (-7.4, -15.2, 0), (-7.4, -13.6, 0), "worried", 0.6), {"lean": 24, "aLf": 70, "aRf": 70}))
    camlerp(S, (-3.3, -11.6, 1.5), (-3.4, -11.9, 1.5), (-6.8, -13.2, 1.1), (-6.8, -12.9, 1.1), 24, 4, shake=0.01)


@shot(60.94, "canal_rises", focus=[])
def s30(S):
    S.mood = "storm"; S.flashes = [1.5]
    S.objanim("flood", lambda u, t: ((0, 0, lerp(-1.55, -0.55, ease(u))), (0, 0, 0), True))
    camlerp(S, (1.6, -10.0, 0.6), (1.2, -8.5, 0.9), (0.0, -1.0, 0.0), (0.0, 0.0, 0.3), 22, 8)


def flood_high(S):
    S.objanim("flood", lambda u, t: ((0, 0, -0.5 + 0.03 * math.sin(t * 2)), (0, 0, 0), True))


@shot(63.32, "school_out", focus=["lk0", "lk1"])
def s31(S):
    S.mood = "storm"; flood_high(S)
    for i, n in enumerate(["lk0", "lk1", "lk2", "k0", "k1"]):
        y = -1.6 + i * 0.8
        S.anim(n, (lambda n, y, i: lambda u, t: walk_to(t + i * 0.1, 1.5, (9.4, y, 0), (7.0, y * 0.6, 0), "worried", 1.4, "run"))(n, y, i))
    camlerp(S, (4.6, -6.0, 1.5), (4.8, -5.4, 1.45), (8.0, -0.3, 1.0), (7.8, -0.2, 1.0), 24, 6)


CROSS = ["lk0", "lk1", "lk2", "lk3", "lk4", "k0", "k1", "rex", "mia"]


def crossing(S, t0, speed=0.75, face="happy", skip=()):
    """Kids cross the bridge from east to west; t0 = seconds already walked when the shot starts."""
    for i, n in enumerate(CROSS):
        if n in skip:
            continue
        lane = (-0.75, 0.0, 0.75)[i % 3]
        xs = 5.6 + (i // 3) * 1.6
        def f(u, t, n=n, lane=lane, xs=xs):
            x = xs - (t + t0) * speed
            d = walk_to(0.5, 1.0, (x + 0.3, lane, 0), (x, lane, 0), face, zfn=lambda xx: deck_z(xx) if abs(xx) < 6 else 0.0)
            d.update(walk((t + t0) * speed / 0.55 * math.pi))
            return d
        S.anim(n, f)


@shot(64.78, "crossing", focus=[])
def s32(S):
    S.mood = "storm"; flood_high(S); S.flashes = [1.8]
    crossing(S, 4.0, face="worried")
    camlerp(S, (1.0, -9.0, 2.6), (0.6, -8.0, 2.3), (1.5, 0.0, 1.2), (1.0, 0.0, 1.3), 24, 8)


# ---------------------------------------------------------------- 33-37 the warning
PIP_BANK = (-4.9, -2.3, EDGE_Z)


@shot(67.54, "look_down", focus=["hero"])
def s33(S):
    S.mood = "storm"; flood_high(S)
    S.anim("hero", lambda u, t: stand(PIP_BANK, heading(1, 0.3), "shock", t, hnod=-18, lean=10))
    camlerp(S, (-3.2, -2.9, 1.95), (-3.3, -2.85, 1.9), head_pos(PIP_BANK), head_pos(PIP_BANK), 34, 3.2)


@shot(68.66, "huge_crack", focus=[])
def s34(S):
    S.mood = "storm"; flood_high(S); S.show("crack_b", "crack_b2"); S.flashes = [0.9]
    camlerp(S, (-3.2, -4.2, 0.75), (-3.25, -3.6, 0.8), (-3.4, -1.5, 0.95), (-3.4, -1.5, 0.95), 28, 4, shake=0.01)


@shot(70.86, "stop", focus=["hero"])
def s35(S):
    S.mood = "storm"; flood_high(S); S.show("crack_b", "crack_b2")
    crossing(S, 6.0)
    S.anim("hero", lambda u, t: merge(stand(PIP_BANK, heading(1, 0.9), "shock", t), {"aLs": 150, "aRs": 150, "aLt": 25 * math.sin(t * 10), "aRt": -25 * math.sin(t * 10)}, talk(t)))
    camlerp(S, (-3.0, -1.9, 1.3), (-3.1, -1.95, 1.32), head_pos(PIP_BANK), head_pos(PIP_BANK), 30, 3.5, shake=0.015)


@shot(72.48, "breaking", focus=["hero"])
def s36(S):
    S.mood = "storm"; flood_high(S); S.show("crack_b", "crack_b2"); S.flashes = [0.7]
    crossing(S, 7.6)
    S.anim("hero", lambda u, t: merge(stand(PIP_BANK, heading(1, 0.8), "scared", t), {"aLs": 150, "aRs": 150, "aLt": 25 * math.sin(t * 10), "aRt": -25 * math.sin(t * 10)}, talk(t)))
    camlerp(S, (-1.0, -7.6, 1.9), (-1.2, -7.1, 1.85), (-3.6, -1.4, 1.0), (-3.6, -1.4, 1.0), 22, 8)


@shot(74.08, "nobody_slowed", focus=[])
def s37(S):
    S.mood = "storm"; flood_high(S)
    crossing(S, 9.2, face="neutral")
    camlerp(S, (-6.9, 0.35, 1.75), (-6.7, 0.3, 1.7), (1.0, 0.0, 1.3), (0.5, 0.0, 1.3), 26, 6)


# ---------------------------------------------------------------- 38-41 they laugh, the crack grows
REX = (-0.3, -0.7, 0)
MIA = (-1.2, 0.3, 0)


def on_deck(p):
    return (p[0], p[1], deck_z(p[0]))


@shot(76.36, "laugh", focus=["rex", "mia"])
def s38(S):
    S.mood = "storm"; flood_high(S); S.flashes = [1.5]
    S.anim("rex", lambda u, t: merge(stand(on_deck(REX), heading(-4.3, -1.5), "laugh", t), point("R", 0), talk(t)))
    S.anim("mia", lambda u, t: merge(stand(on_deck(MIA), heading(-4.8, -2.3), "laugh", t), {"aLf": 60, "aRf": 60, "lean": 8}))
    camlerp(S, (-2.4, -3.3, 2.5), (-2.3, -3.1, 2.45), (-0.8, -0.1, 1.95), (-0.8, -0.1, 1.95), 26, 4)


@shot(78.98, "probably_lying", focus=["mia"])
def s39(S):
    S.mood = "storm"; flood_high(S)
    S.anim("rex", lambda u, t: stand(on_deck(REX), heading(-4.3, -1.5), "laugh", t))
    S.anim("mia", lambda u, t: merge(stand(on_deck(MIA), heading(-4.8, -2.3), "cheeky", t), talk(t)))
    camlerp(S, (-1.6, -2.3, 2.15), (-1.55, -2.15, 2.15), head_pos(on_deck(MIA), 0.82), head_pos(on_deck(MIA), 0.82), 34, 3)


@shot(80.68, "crack_bigger", focus=[])
def s40(S):
    S.mood = "storm"; flood_high(S); S.show("crack_b", "crack_b2", "crack_x", "crack_x2"); S.flashes = [0.4]
    camlerp(S, (-2.8, -4.4, 0.8), (-2.9, -3.9, 0.85), (-3.4, -1.5, 0.95), (-3.4, -1.5, 1.0), 26, 4, shake=0.02)


@shot(82.08, "little_kids", focus=["lk3"])
def s41(S):
    S.mood = "storm"; flood_high(S); S.show("crack_deck")
    crossing(S, 11.0, face="neutral", skip=("rex", "mia"))
    camlerp(S, (-5.6, 0.3, 1.45), (-5.4, 0.3, 1.4), (-0.5, 0.0, 0.9), (-0.7, 0.0, 0.9), 26, 4)


# ---------------------------------------------------------------- 42-46 Juno on the railing
JX = -2.0


def juno_rail(t, face="determined", **kw):
    return stand((JX, RAIL_Y, rail_z(JX)), heading(1, 0.15), face, t, **kw)


@shot(83.88, "railing_jump", focus=["juno"])
def s42(S):
    S.mood = "storm"; flood_high(S)
    def j(u, t):
        k = min(1.0, t / 0.7)
        z = lerp(deck_z(JX), rail_z(JX), k) + 0.45 * math.sin(k * math.pi)
        d = stand((lerp(JX, JX, k), lerp(-0.6, RAIL_Y, k), z), heading(1, 0.15), "determined", t)
        if k < 1:
            d.update({"lLf": 50, "lRf": 30, "aLs": 60, "aRs": 60})
        return d
    S.anim("juno", j)
    camlerp(S, (-2.2, -5.0, 1.4), (-2.4, -4.6, 1.5), (JX, -1.2, 1.9), (JX, -1.3, 2.1), 28, 4)


@shot(85.34, "telling_truth", focus=["juno"])
def s43(S):
    S.mood = "storm"; flood_high(S); S.flashes = [2.2]
    S.anim("juno", lambda u, t: merge(juno_rail(t, "angry"), {"aLs": 140, "aRs": 140}, talk(t)))
    hz = rail_z(JX) + 1.27
    camlerp(S, (JX + 2.2, -2.7, hz - 0.1), (JX + 2.0, -2.6, hz - 0.05), (JX, RAIL_Y, hz), (JX, RAIL_Y, hz), 30, 3.5)


@shot(88.48, "look_tail", focus=["juno"])
def s44(S):
    S.mood = "storm"; flood_high(S)
    S.anim("juno", lambda u, t: juno_rail(t, "determined", aLs=20, aRs=20))
    for i, (n, x, y) in enumerate([("k0", -0.4, -0.95), ("k1", 0.3, 1.1), ("lk2", -0.9, 0.4), ("rex", 0.6, -0.5)]):
        S.anim(n, (lambda n, x, y: lambda u, t: stand((x, y, deck_z(x)), heading(JX - x, RAIL_Y - y), "shock", t))(n, x, y))
    camlerp(S, (1.6, 0.9, 2.2), (1.4, 0.8, 2.15), (JX + 0.6, RAIL_Y, 1.9), (JX + 0.5, RAIL_Y, 1.85), 24, 6)


@shot(90.0, "didnt_move", focus=["juno"])
def s45(S):
    S.mood = "storm"; flood_high(S)
    S.anim("juno", lambda u, t: juno_rail(t, "determined", aLs=15, aRs=15))
    tz = rail_z(JX) + 0.55
    camlerp(S, (JX - 2.3, -0.2, tz + 0.55), (JX - 2.2, -0.25, tz + 0.5), (JX, RAIL_Y, tz + 0.3), (JX, RAIL_Y, tz + 0.3), 30, 3.5)


@shot(91.28, "not_little2", focus=["juno"])
def s46(S):
    S.mood = "storm"; flood_high(S)
    S.anim("juno", lambda u, t: juno_rail(t, "determined", aLs=15, aRs=15))
    hz = rail_z(JX) + 1.27
    camlerp(S, (JX + 1.2, -2.9, hz - 0.2), (JX + 1.0, -2.8, hz - 0.15), (JX, RAIL_Y, hz), (JX, RAIL_Y, hz), 36, 3)


# ---------------------------------------------------------------- 47-50 rescue and crash
@shot(92.64, "turned_around", focus=[])
def s47(S):
    S.mood = "storm"; flood_high(S)
    for i, n in enumerate(["k0", "k1", "rex", "mia", "lk3"]):
        x0 = -0.6 + i * 0.9
        y = (-0.6, 0.3, 0.8, -0.2, 0.5)[i]
        S.anim(n, (lambda n, x0, y: lambda u, t: kid_walk(n, t, 1.9, (x0, y, 0), (x0 - 4.5, y * 0.5, 0), "scared", speed=1.5, style="run"))(n, x0, y))
    camlerp(S, (-1.0, -8.0, 2.4), (-1.4, -7.4, 2.2), (-2.0, 0.0, 1.0), (-3.0, 0.0, 1.0), 24, 8)


def carry(S, who, kid, a, b, dur, face="determined", kface="scared", delay=0.0):
    def c(u, t):
        tt = max(0.0, t - delay)
        return walk_to(tt, dur, a, b, face, zfn=lambda x: deck_z(x) if abs(x) < 6 else 0.0, aLf=75, aRf=75, aLs=-15, aRs=-15)
    S.anim(who, c)
    def k(u, t):
        d = c(u, t)
        x, y, z = d["loc"]
        yaw = math.radians(d["yaw"])
        fx, fy = -math.sin(yaw), -math.cos(yaw)   # forward vector for yaw (0 faces -Y)
        return {"loc": (x + fx * 0.35, y + fy * 0.35, z + 0.62), "yaw": d["yaw"] + 180, "face": kface,
                "lLf": 70, "lRf": 70, "aLf": 80, "aRf": 80, "aLs": -20, "aRs": -20, "hnod": 5}
    S.anim(kid, k)


@shot(94.6, "carry", focus=["hero", "juno"])
def s48(S):
    S.mood = "storm"; flood_high(S)
    carry(S, "hero", "lk0", (-1.8, -0.4, 0), (-6.6, -0.6, 0), 1.9)
    carry(S, "juno", "lk1", (-0.8, 0.95, 0), (-5.8, 1.0, 0), 1.9, delay=0.2)
    camlerp(S, (-5.0, -5.4, 2.6), (-5.4, -5.0, 2.5), (-3.4, 0.2, 1.0), (-4.8, 0.3, 1.0), 24, 6)


@shot(96.36, "one_by_one", focus=["juno"])
def s49(S):
    S.mood = "storm"; flood_high(S)
    carry(S, "juno", "lk2", (-3.4, 0.4, 0), (-6.9, 0.8, 0), 1.0)
    S.anim("lk0", lambda u, t: stand((-7.4, -1.6, 0), heading(1, 0.5), "worried", t))
    S.anim("hero", lambda u, t: walk_to(t, 1.1, (-6.8, -0.8, 0), (-4.8, -0.4, 0), "determined", 1.4, "run", zfn=lambda x: deck_z(x) if abs(x) < 6 else 0.0))
    camlerp(S, (-8.0, -3.0, 1.3), (-8.0, -2.6, 1.3), (-5.4, 0.3, 1.0), (-5.8, 0.4, 1.0), 26, 5)


@shot(97.5, "last_jump", focus=["hero", "lk4"])
def s50(S):
    S.mood = "storm"; flood_high(S); S.show("crack_deck")
    def lk(u, t):
        k = min(1.0, t / 0.8)
        x = lerp(-4.4, -6.0, k)
        z = lerp(deck_z(-4.4), 0.0, k) + 0.9 * math.sin(k * math.pi)
        d = stand((x, 0.0, z), -90, "scared" if k < 1 else "joy", t)
        if k < 1:
            d.update({"aLs": 150, "aRs": 150, "lLf": 40, "lRf": -20})
        return d
    S.anim("lk4", lk)
    S.anim("hero", lambda u, t: stand((-6.7, -0.1, 0), 90, "determined", t, aLf=80, aRf=80))
    camlerp(S, (-7.6, -3.3, 0.7), (-7.5, -3.1, 0.75), (-5.6, 0.0, 1.1), (-6.0, 0.0, 0.9), 26, 4, shake=0.01)


@shot(98.8, "crash", focus=[])
def s51(S):
    S.mood = "storm"; flood_high(S); S.flashes = [0.3]
    def fallk(t, d0=0.15):
        k = max(0.0, min(1.0, (t - d0) / 0.9))
        return k * k
    S.objanim("brk_L", lambda u, t: (None, (0, math.radians(55 * fallk(t)), 0), True))
    S.objanim("brk_R", lambda u, t: (None, (0, math.radians(-24 * fallk(t, 0.3)), 0), True))
    S.anim("hero", lambda u, t: stand((-7.0, -0.8, 0), 90, "shock", t))
    S.anim("juno", lambda u, t: stand((-7.4, 0.4, 0), 90, "shock", t))
    for i, n in enumerate(["lk0", "lk1", "lk2", "lk4"]):
        S.anim(n, (lambda n, i: lambda u, t: stand((-7.9 - 0.5 * i, -1.6 + i * 0.9, 0), 90, "shock", t))(n, i))
    camlerp(S, (1.5, -11.0, 3.2), (1.2, -10.4, 3.0), (-1.5, 0.0, 0.2), (-1.5, 0.0, 0.0), 24, 8, shake=0.03)


def crashed(S):
    S.objanim("brk_L", lambda u, t: (None, (0, math.radians(55), 0), True))
    S.objanim("brk_R", lambda u, t: (None, (0, math.radians(-24), 0), True))


# ---------------------------------------------------------------- 51-56 after
@shot(100.84, "town_saw", focus=[])
def s52(S):
    S.mood = "rise"; crashed(S); flood_high(S)
    crowd = [("a0", -7.4, -4.0), ("a1", -6.4, -4.6), ("a3", -7.8, 3.0), ("k2", -6.2, 3.6), ("hero", -6.0, -1.2), ("juno", -6.0, 0.2),
             ("a2", 6.4, -3.8), ("a4", 7.2, 3.4), ("teacher", 6.0, 2.0), ("k5", 6.6, -2.0)]
    for i, (n, x, y) in enumerate(crowd):
        face = "joy" if n in ("hero", "juno") else ("shock" if i % 2 else "happy")
        S.anim(n, (lambda n, x, y, face: lambda u, t: stand((x, y, 0), heading(-x, -y * 0.3), face, t))(n, x, y, face))
    camlerp(S, (-3.0, -8.0, 2.4), (-3.2, -7.4, 2.2), (-5.8, -1.0, 1.0), (-5.6, -0.8, 1.0), 22, 8)


PIP_TALK = (-6.5, -20.0, 0)


@shot(102.44, "no_peek", focus=["hero"])
def s53(S):
    S.mood = "day"
    S.anim("hero", lambda u, t: walk_to(t, 1.8, (-6.5, -16.5, 0), (-6.5, -19.6, 0), "happy"))
    S.anim("rex", lambda u, t: stand((-5.5, -20.6, 0), heading(-1, 2), "happy", t, **wave(t)))
    S.anim("mia", lambda u, t: stand((-7.5, -20.6, 0), heading(1, 2), "happy", t))
    camlerp(S, (-6.6, -24.4, 1.35), (-6.6, -23.8, 1.3), (-6.5, -19.0, 1.05), (-6.5, -19.6, 1.1), 28, 4)


@shot(104.22, "listen", focus=["hero"])
def s54(S):
    S.mood = "day"
    S.anim("hero", lambda u, t: merge(stand(PIP_TALK, 180, "happy", t), talk(t)))
    for i, (n, x) in enumerate([("k0", -7.6), ("k1", -5.4), ("k2", -8.1)]):
        S.anim(n, (lambda n, x, i: lambda u, t: stand((x, -18.3 - (0.9 if x < -8 else 0), 0), heading(-6.5 - x, -1.6), "happy", t, hnod=5 * math.sin(t * 4 + i)))(n, x, i))
    camlerp(S, (-6.5, -16.4, 1.7), (-6.5, -16.8, 1.65), head_pos(PIP_TALK), head_pos(PIP_TALK), 28, 4)


@shot(105.3, "still_sits", focus=["hero", "juno"])
def s55(S):
    S.inroom("classroom"); S.mood = "day"
    S.anim("hero", lambda u, t: pip_sit("laugh", t, hyaw=25))
    S.anim("juno", lambda u, t: sit((1.2, 1.45, 0), 0, "laugh", t, hyaw=-25))
    camlerp(S, (0.6, -2.2, 1.45), (0.6, -1.7, 1.35), (0.6, 1.4, 0.95), (0.6, 1.4, 0.95), 26, 5)


@shot(107.5, "still_no_tail", focus=["hero"])
def s56(S):
    S.mood = "rise"
    S.anim("hero", lambda u, t: stand(PIP_HOME, 70, "happy", t, twist=-35, hyaw=-55, aLs=30, aRs=30))
    camlerp(S, (-8.0, 1.0, 1.15), (-7.9, 0.8, 1.05), (-6.3, 0.0, 0.85), (-6.3, 0.0, 0.85), 30, 3.5)


@shot(109.14, "truth_needs_none", focus=["hero", "juno"])
def s57(S):
    S.mood = "rise"
    S.anim("hero", lambda u, t: stand((-6.5, -4.0, 0), heading(0.6, -1), "joy", t))
    S.anim("juno", lambda u, t: stand((-7.1, -4.5, 0), heading(0.4, -1), "happy", t, aLs=10))
    camlerp(S, (-5.3, -7.2, 1.3), (-4.4, -9.4, 2.6), (-6.3, -4.3, 1.1), (-6.3, -4.3, 1.0), 30, 4)
