"""Shots for: My Cloud Only Rains 🌧️ (one @shot per narration beat; times from voice/lines.json).
Canal town: Pip's house west (front x=-8.75, y=0), school east (x=+9, y=0). Bakery stall east street (7.55,-22),
Kiko's garden (6.4,-27.5), party table (-6.9,-12). Every character has <name>_cloud above the head (extra.py)."""
import math
from direct import *

KS = {"teacher": 1.05, "grandpa": 1.05, "baker": 1.05, "mom": 1.05, "a0": 1.05, "a1": 1.05, "a2": 1.05, "a3": 1.05,
      "a4": 1.05, "a5": 1.05, "lk0": 0.55, "lk1": 0.55, "lk2": 0.55, "lk3": 0.55, "lk4": 0.55}


def sc(n):
    return KS.get(n, 0.85)


def fwd(yaw):
    r = math.radians(yaw); return math.sin(r), -math.cos(r)


def front(loc, yaw, d, side=0.0, z=1.3):
    fx, fy = fwd(yaw); px, py = -fy, fx
    return (loc[0] + fx * d + px * side, loc[1] + fy * d + py * side, z)


def look(loc, s=0.85, up=0.3):
    h = head_pos(loc, s); return (h[0], h[1], h[2] + up)


def cu(S, loc, yaw, s=0.85, d=2.0, side=0.35, lens=32, up=0.3, push=0.35, z=None, f=3.2):
    """Close-up from the front: face + the cloud above it, slow push-in."""
    hz = head_pos(loc, s)[2] if z is None else z
    camlerp(S, front(loc, yaw, d, side, hz + 0.05), front(loc, yaw, d - push, side * 0.85, hz + 0.05), look(loc, s, up), look(loc, s, up), lens, f)


def two(S, a, b, d=3.4, lens=24, z=1.35, up=0.35, f=5, side=1):
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * side, dx / L * side
    camlerp(S, (m[0] + nx * d, m[1] + ny * d, z), (m[0] + nx * (d - 0.4), m[1] + ny * (d - 0.4), z), look(m, 0.85, up), look(m, 0.85, up), lens, f)


def face_to(a, b):
    return heading(b[0] - a[0], b[1] - a[1])


def crowd(S, names, x0, y0, yaw, face="happy", dx=0.9, dy=0.0, rows=1, act=None):
    for i, n in enumerate(names):
        x = x0 + (i % max(1, len(names) // rows)) * dx + (i // max(1, len(names) // rows)) * 0.6
        y = y0 + (i % max(1, len(names) // rows)) * dy - (i // max(1, len(names) // rows)) * 0.8
        S.anim(n, (lambda n, x, y, i: lambda u, t: merge(stand((x, y, 0), yaw, face, t + i), act(t, i) if act else {}))(n, x, y, i))


def cloud_scale(S, names, k0, k1):
    for n in names:
        S.objanim(f"{n}_cloud", (lambda u, t: (None, (0, 0, 0), True, (lerp(k0, k1, ease(u)),) * 3)))


# ================================================================ 1 the rule
@shot(0.0, "rule", focus=["k0", "k1"])
def s01(S):
    S.mood = "day"
    for i, (n, x, y) in enumerate((("k0", -6.2, -9), ("k1", -7.0, -10.5), ("a0", -6.0, -13), ("k2", -7.2, -14.5), ("a1", -6.4, -17), ("k3", -7.0, -19))):
        S.anim(n, (lambda n, x, y: lambda u, t: walk_to(t, 2.7, (x, y, 0), (x, y + 2.0, 0), "happy"))(n, x, y))
    camlerp(S, (-4.6, -4.2, 2.6), (-4.8, -5.2, 2.3), (-6.6, -10.5, 1.4), (-6.6, -11.5, 1.5), 26, 7)


@shot(2.64, "feel", focus=["k0"])
def s02(S):
    S.mood = "day"
    p = (-6.4, -9.0, 0)
    S.anim("k0", lambda u, t: merge(stand(p, 200, "laugh", t), cheer(t)))
    S.anim("k1", lambda u, t: stand((-7.3, -8.2, 0), 150, "joy", t))
    cu(S, p, 200, d=2.3, side=0.5, lens=30)


@shot(4.66, "sunshine", focus=["a0", "a1"])
def s03(S):
    S.mood = "day"
    C3 = (6.4, -10.6)
    S.anim("a0", lambda u, t: merge(stand((6.0, -6.0, 0), face_to((6.0, -6.0), C3), "joy", t), wave(t)))
    S.anim("a1", lambda u, t: merge(stand((7.1, -6.4, 0), face_to((7.1, -6.4), C3), "happy", t), talk(t)))
    S.anim("lk0", lambda u, t: merge(stand((6.6, -7.2, 0), face_to((6.6, -7.2), C3), "laugh", t), cheer(t)))
    camlerp(S, (6.4, -10.6, 1.2), (6.4, -10.1, 1.3), (6.6, -6.3, 1.8), (6.6, -6.3, 1.9), 26, 5)


@shot(6.98, "thunder", focus=["teacher", "rex"])
def s04(S):
    S.inroom("classroom"); S.mood = "day"
    S.anim("teacher", lambda u, t: merge(stand((1.0, 2.2, 0), -95, "angry", t), point("R", 5), {"bob": 0.02 * math.sin(t * 20)}))
    S.anim("rex", lambda u, t: stand((-0.5, 2.2, 0), 90, "scared", t, **scared_pose(t)))
    camlerp(S, (0.3, -1.3, 1.75), (0.3, -1.0, 1.75), (0.3, 2.2, 1.85), (0.3, 2.2, 1.9), 24, 4)


@shot(9.92, "rainbow", focus=["grandpa"])
def s05(S):
    S.mood = "day"
    p = (-6.8, 6.0, 0)
    S.anim("grandpa", lambda u, t: merge(stand(p, -160, "laugh", t), talk(t), {"lean": 5 * math.sin(t * 6)}))
    S.anim("lk1", lambda u, t: merge(stand((-6.0, 4.9, 0), 30, "laugh", t), cheer(t)))
    S.anim("lk2", lambda u, t: merge(stand((-7.4, 4.8, 0), -20, "joy", t), cheer(t, 2)))
    cu(S, p, -160, s=1.05, d=3.2, side=-0.4, lens=26, up=0.5, f=4)


@shot(12.92, "crush", focus=["mia"])
def s06(S):
    S.mood = "day"
    S.anim("mia", lambda u, t: stand((6.3, 10.0, 0), face_to((6.3, 10.0), (5.3, 7.7)), "blush", t, aLf=40, aRf=40, aLs=-30, aRs=-30))
    S.anim("sam", lambda u, t: merge(walk_to(t, 2.6, (7.6, 6.5, 0), (7.6, 8.0, 0), "neutral")))
    camlerp(S, (5.2, 7.6, 1.45), (5.4, 8.0, 1.45), look((6.3, 10.0, 0)), look((6.3, 10.0, 0)), 30, 3.2)


@shot(15.62, "party", focus=["k3"])
def s07(S):
    S.mood = "day"; S.show("party")
    names = ["k2", "k3", "k4", "k5", "a2", "lk3", "k6"]
    for i, n in enumerate(names):
        x, y = -6.0 + 0.95 * (i % 2) - 0.2 * i, -10.4 - 0.55 * i
        S.anim(n, (lambda n, x, y, i: lambda u, t: merge(stand((x, y, 0), face_to((x, y), (-3.4, -16.6)) + 20 * (i % 3 - 1), "joy", t), cheer(t, i)))(n, x, y, i))
    camlerp(S, (-3.4, -16.6, 2.9), (-3.6, -15.6, 2.6), (-6.4, -12.0, 1.2), (-6.4, -12.0, 1.2), 22, 7)


# ================================================================ 3 Pip
@shot(18.16, "pip", focus=["hero"])
def s08(S):
    S.mood = "day"
    p = (-6.5, 1.2, 0)
    S.anim("hero", lambda u, t: merge(stand(p, 70, "sad", t), talk(t, 0.6)))
    cu(S, p, 70, d=2.1, side=0.3, lens=30, up=0.4)


@shot(20.3, "birthday", focus=["hero"])
def s09(S):
    S.mood = "day"; S.show("party")
    p = (-6.0, -12.0, 0)
    S.anim("hero", lambda u, t: stand(p, -90, "sad", t, aLf=40, aRf=40))
    S.anim("k4", lambda u, t: stand((-6.8, -14.4, 0), 10, "worried", t))
    S.anim("k5", lambda u, t: stand((-7.4, -9.6, 0), 170, "worried", t))
    cu(S, p, -90, d=2.6, side=-0.6, lens=28, up=0.3, f=4)


@shot(22.12, "drizzle", focus=["rex", "mia"])
def s10(S):
    S.inroom("classroom"); S.mood = "day"
    S.anim("rex", lambda u, t: merge(stand((-1.4, 1.4, 0), 160, "laugh", t), point("R", 10), {"lean": 8 * math.sin(t * 8)}))
    S.anim("mia", lambda u, t: merge(stand((0.3, 1.6, 0), -160, "laugh", t), {"aLf": 70}))
    S.anim("k6", lambda u, t: merge(stand((1.6, 1.9, 0), -150, "laugh", t), cheer(t)))
    S.anim("hero", lambda u, t: stand((-2.4, -0.9, 0), 30, "sad", t))
    camlerp(S, (-0.4, -2.6, 1.5), (-0.4, -2.3, 1.5), (-0.5, 1.6, 1.4), (-0.5, 1.6, 1.4), 20, 5)


@shot(23.54, "alone", focus=["hero"])
def s11(S):
    S.inroom("classroom"); S.mood = "day"
    S.anim("hero", lambda u, t: sit((-1.8, -0.6, 0), 180, "sad", t, seat_h=0.45))
    for i, (n, x) in enumerate((("rex", 1.8), ("mia", 1.4), ("k6", 2.2), ("sam", 1.8))):
        S.anim(n, (lambda n, x, i: lambda u, t: sit((x, 0.9 if i % 2 else -0.6, 0), 180 - 10 * i, "smug", t, seat_h=0.45))(n, x, i))
    camlerp(S, (-1.2, -2.9, 2.2), (-1.5, -2.7, 2.0), (-1.0, 0.2, 0.9), (-1.4, 0.0, 0.9), 22, 6)


@shot(25.64, "towel", focus=["mom", "hero"])
def s12(S):
    S.mood = "day"; S.show("towel")
    S.anim("mom", lambda u, t: merge(stand((-8.2, 0.3, 0), 100, "happy", t), {"aRf": 70}))
    S.anim("hero", lambda u, t: walk_to(t, 1.6, (-5.8, -0.6, 0), (-7.3, 0.1, 0), "shy" if False else "blush"))
    camlerp(S, (-5.0, 3.4, 1.5), (-5.3, 3.0, 1.45), (-7.6, 0.0, 1.5), (-7.6, 0.0, 1.5), 24, 5)


# ================================================================ 4 Kiko
@shot(27.84, "met_kiko", focus=["kiko"])
def s13(S):
    S.mood = "day"
    S.anim("kiko", lambda u, t: walk_to(t, 1.4, (-6.4, -5.5, 0), (-6.4, -3.4, 0), "happy"))
    S.anim("hero", lambda u, t: stand((-6.7, 0.0, 0), 0, "lookup", t))
    camlerp(S, (-6.0, 2.0, 1.5), (-6.0, 1.8, 1.5), (-6.4, -3.6, 1.8), (-6.4, -3.6, 1.9), 30, 4)


@shot(29.2, "golden", focus=["kiko"])
def s14(S):
    S.mood = "day"
    p = (-6.4, -3.2, 0)
    S.anim("kiko", lambda u, t: merge(stand(p, 15, "joy", t), wave(t)))
    camlerp(S, (-6.0, -5.6, 0.9), (-6.0, -5.2, 0.95), look(p, 0.85, 0.5), look(p, 0.85, 0.6), 28, 3.2)


@shot(31.92, "everyone", focus=["kiko"])
def s15(S):
    S.mood = "day"
    p = (6.4, -6.0, 0)
    S.anim("kiko", lambda u, t: merge(stand(p, -90, "joy", t), talk(t)))
    for i, (n, a) in enumerate((("k0", 40), ("k1", 100), ("k2", 155), ("mia", 280), ("k7", 330))):
        x, y = p[0] + 1.15 * math.cos(math.radians(a)), p[1] + 1.15 * math.sin(math.radians(a))
        S.anim(n, (lambda n, x, y, i: lambda u, t: merge(stand((x, y, 0), face_to((x, y), p), "joy", t + i), cheer(t, i) if i % 2 else {}))(n, x, y, i))
    camlerp(S, (3.4, -8.2, 2.4), (3.6, -7.8, 2.3), (6.4, -6.0, 1.5), (6.4, -6.0, 1.5), 24, 6)


@shot(33.5, "crying", focus=["kiko"])
def s16(S):
    S.mood = "day"; S.show("bakery", "garden_dry")
    S.anim("kiko", lambda u, t: sit((6.2, -16, 0), 200, "cry", t, seat_h=0.3))
    S.anim("hero", lambda u, t: stand((6.6, -13.4, 0), 190, "worried", t, lean=10))
    camlerp(S, (5.0, -11.6, 1.55), (5.2, -12, 1.5), (6.3, -15.6, 1.0), (6.3, -15.8, 1.0), 28, 4)


@shot(36.34, "dying", focus=["kiko"])
def s17(S):
    S.mood = "day"; S.show("bakery", "garden_dry")
    S.anim("kiko", lambda u, t: sit((6.2, -16, 0), 200, "sad", t, seat_h=0.3))
    camlerp(S, (5.0, -19.4, 0.6), (5.2, -19, 0.7), (6.3, -16.6, 0.8), (6.3, -16.4, 1.2), 26, 4)


@shot(39.3, "need_rain", focus=["kiko", "hero"])
def s18(S):
    S.mood = "day"; S.show("bakery", "garden_dry")
    a, b = (6.0, -16.2, 0), (6.0, -14.6, 0)
    S.anim("kiko", lambda u, t: merge(stand(a, face_to(a, b), "sad", t), talk(t), {"aRf": 60}))
    S.anim("hero", lambda u, t: stand(b, face_to(b, a), "worried", t))
    two(S, a, b, d=3.2, lens=24, side=1)


@shot(41.96, "watering", focus=["hero", "kiko"])
def s19(S):
    S.mood = "day"; S.show("bakery", "garden_dry")
    S.anim("hero", lambda u, t: stand((6.3, -17.5, 0.18), -90, "happy", t))
    S.anim("kiko", lambda u, t: merge(stand((5.3, -17.2, 0), 100, "joy", t), cheer(t)))
    camlerp(S, (3.6, -18.8, 1.6), (3.8, -18.4, 1.6), (6.0, -17.2, 1.3), (6.0, -17.2, 1.3), 26, 5)


@shot(44.54, "dont_tell", focus=["kiko"])
def s20(S):
    S.mood = "day"; S.show("bakery", "garden_dry")
    p = (5.6, -16, 0)
    S.anim("kiko", lambda u, t: stand(p, -120, "hush", t, aRf=150, aRs=20))
    cu(S, p, -120, d=1.8, side=0.3, lens=34, up=0.35)


@shot(46.46, "never_did", focus=["hero"])
def s21(S):
    S.mood = "day"; S.show("bakery", "garden_dry")
    p = (5.0, -14.8, 0)
    S.anim("hero", lambda u, t: stand(p, -100, "happy", t))
    cu(S, p, -100, d=1.8, side=-0.3, lens=34, up=0.4)


@shot(47.38, "tall", focus=["hero", "kiko"])
def s22(S):
    S.mood = "day"; S.show("bakery", "garden_tall")
    S.anim("hero", lambda u, t: stand((5.5, -17, 0), -100, "joy", t))
    S.anim("kiko", lambda u, t: merge(stand((5.5, -18, 0), -80, "laugh", t), cheer(t)))
    camlerp(S, (3.9, -18.6, 0.35), (4.0, -18.3, 0.4), (6.0, -17.4, 1.7), (6.0, -17.4, 1.9), 22, 5)


# ================================================================ 5 the fire
@shot(49.52, "hottest", focus=["k0"])
def s23(S):
    S.mood = "rise"
    S.anim("k0", lambda u, t: stand((-6.4, -4.0, 0), 160, "worried", t, aRf=150, aRt=30 * math.sin(t * 14)))
    S.anim("k1", lambda u, t: stand((-7.0, -6.4, 0), 140, "sleepy", t, lean=12))
    S.anim("a3", lambda u, t: stand((-6.2, -6.4, 0), 170, "worried", t, aLf=150))
    camlerp(S, (-4.8, -1.6, 1.3), (-5.0, -1.9, 1.3), (-6.6, -5.0, 1.4), (-6.6, -5.0, 1.4), 24, 5)


@shot(51.26, "oven_fire", focus=["baker"])
def s24(S):
    S.mood = "rise"; S.show("bakery", "fire"); S.flicker("fire0"); S.flicker("fire4")
    S.anim("baker", lambda u, t: walk_to(t, 1.5, (8.35, -21.0, 0), (6.4, -19.8, 0), "shock", style="run", aLs=150, aRs=150))
    camlerp(S, (4.4, -17.4, 1.5), (4.6, -17.8, 1.6), (7.4, -21.0, 1.4), (7.6, -21.4, 1.6), 24, 5, shake=0.02)


@shot(53.06, "roofs", focus=[])
def s25(S):
    S.mood = "rise"; S.show("bakery", "fire", "smoke")
    for i in range(5): S.flicker(f"fire{i}")
    camlerp(S, (2.0, -10.0, 4.4), (2.3, -11.0, 4.8), (9.0, -21.0, 4.0), (9.0, -21.5, 4.4), 22, 8)


@shot(54.56, "scared", focus=["k0", "k1"])
def s26(S):
    S.mood = "rise"; S.show("bakery", "fire", "smoke")
    names = ["k0", "k1", "k2", "a0", "k3"]
    for i, n in enumerate(names):
        x, y = 5.8 + 0.5 * i, -12.5 - 0.35 * i
        S.anim(n, (lambda n, x, y, i: lambda u, t: stand((x, y, 0), 5, "scared", t + i, **scared_pose(t + i)))(n, x, y, i))
    cloud_scale(S, names, 1.0, 0.45)
    camlerp(S, (6.8, -17.8, 1.2), (6.8, -17.4, 1.25), (6.8, -13.4, 1.9), (6.8, -13.4, 2.0), 24, 5)


@shot(56.34, "dry", focus=["baker"])
def s27(S):
    S.mood = "rise"; S.show("smoke")
    p = (5.25, -14.0, 0)
    S.anim("baker", lambda u, t: stand(p, -90, "shock", t, aRf=70, aLf=70, lean=25))
    camlerp(S, (2.4, -15.6, 0.4), (2.6, -15.2, 0.6), (5.0, -14.0, 1.3), (5.0, -14.0, 1.4), 24, 5)


# ================================================================ 6 the rescue
@shot(59.32, "run", focus=["hero"])
def s28(S):
    S.mood = "rise"; S.show("bakery", "fire", "smoke"); S.flicker("fire0"); S.flicker("fire1")
    S.anim("hero", lambda u, t: walk_to(t, 2.0, (6.4, -11.0, 0), (6.6, -16.5, 0), "determined", style="run"))
    camfollow(S, lambda t: (6.5, -11.0 - 2.75 * min(t, 2.0), 0), (-1.6, 2.6, 1.4), (0, -1.0, 1.2), 26, 4)


@shot(61.36, "hiss", focus=["hero"])
def s29(S):
    S.mood = "rise"; S.show("bakery", "fire", "smoke", "steam"); S.flicker("fire0"); S.flicker("fire4")
    p = (6.5, -20.6, 0)
    S.anim("hero", lambda u, t: stand(p, 180, "determined", t, aLf=70, aRf=70))
    camlerp(S, (5.0, -18.0, 1.4), (5.1, -18.3, 1.45), (7.2, -21.8, 1.6), (7.2, -21.8, 1.6), 26, 4)


@shot(63.12, "too_big", focus=["hero"])
def s30(S):
    S.mood = "rise"; S.show("bakery", "fire", "smoke"); [S.flicker(f"fire{i}") for i in range(5)]
    p = (6.4, -19.6, 0)
    S.anim("hero", lambda u, t: stand(p, 175, "scared", t, **scared_pose(t)))
    camlerp(S, (6.6, -14.4, 0.5), (6.6, -14.8, 0.6), (7.6, -21.0, 3.0), (7.6, -21.0, 3.3), 22, 6)


@shot(66.22, "harder", focus=["kiko"])
def s31(S):
    S.mood = "rise"; S.show("smoke")
    p = (5.6, -15.0, 0)
    S.anim("kiko", lambda u, t: merge(stand(p, 160, "determined", t), talk(t, 1.5), {"aRf": 90}))
    cu(S, p, 160, d=2.0, side=0.4, lens=32, up=0.35)


@shot(68.08, "cant", focus=["hero"])
def s32(S):
    S.mood = "rise"; S.show("bakery", "fire", "smoke"); S.flicker("fire0")
    p = (6.4, -19.2, 0)
    S.anim("hero", lambda u, t: merge(stand(p, -20, "cry", t), talk(t, 0.6)))
    cu(S, p, -20, d=2.0, side=-0.3, lens=32, up=0.4)


@shot(70.88, "kiko_comes", focus=["kiko"])
def s33(S):
    S.mood = "rise"; S.show("bakery", "fire", "smoke"); S.flicker("fire0")
    S.anim("kiko", lambda u, t: walk_to(t, 2.3, (5.8, -15.4, 0), (5.9, -18.6, 0), "determined"))
    S.anim("hero", lambda u, t: stand((6.4, -19.4, 0), -20, "sad", t))
    camlerp(S, (4.2, -20.4, 1.3), (4.3, -20.2, 1.3), (5.9, -16.6, 1.6), (6.0, -18.4, 1.6), 26, 4)


@shot(73.4, "together", focus=["kiko", "hero"])
def s34(S):
    S.mood = "rise"; S.show("bakery", "fire", "smoke")
    S.anim("kiko", lambda u, t: stand((5.75, -19.3, 0), 0, "shut", t))
    S.anim("hero", lambda u, t: stand((6.55, -19.3, 0), 0, "worried", t))
    camlerp(S, (6.1, -22.4, 1.5), (6.1, -22.0, 1.5), (6.15, -19.3, 1.7), (6.15, -19.3, 1.75), 24, 4)


@shot(75.74, "grey", focus=["kiko"])
def s35(S):
    S.mood = "rise"; S.show("smoke")
    p = (5.75, -19.3, 0)
    S.anim("kiko", lambda u, t: stand(p, 0, "shut", t))
    S.objanim("kiko_cloud", lambda u, t: (None, (0, 0, 0), True, (max(0.001, 1 - u * 1.4),) * 3))
    S.objanim("kiko_gcloud", lambda u, t: (None, (0, 0, 0), True, (max(0.001, u * 1.4 - 0.4),) * 3))
    camlerp(S, (5.6, -21.4, 1.6), (5.6, -21.0, 1.65), look(p, 0.85, 0.55), look(p, 0.85, 0.6), 30, 3.2)


@shot(77.44, "joined", focus=["kiko", "hero"])
def s36(S):
    S.mood = "rise"; S.show("bakery", "fire", "smoke")
    S.anim("kiko", lambda u, t: stand((5.75, -19.3, 0), 0, "shut", t))
    S.anim("hero", lambda u, t: stand((6.55, -19.3, 0), -10, "shock", t))
    S.objanim("kiko_cloud", lambda u, t: (None, (0, 0, 0), True, (0.001,) * 3))
    S.objanim("kiko_gcloud", lambda u, t: (None, (0, 0, 0), True, (max(0.001, 1 - u),) * 3))
    S.objanim("hero_cloud", lambda u, t: (None, (0, 0, 0), True, (1 + 0.8 * ease(u),) * 3))
    camlerp(S, (6.0, -22.6, 1.3), (6.0, -22.2, 1.4), (6.2, -19.3, 2.1), (6.2, -19.3, 2.3), 24, 4)


@shot(78.82, "kids_come", focus=["k0", "k1"])
def s37(S):
    S.mood = "rise"; S.show("smoke")
    for i, n in enumerate(["k0", "k1", "k2", "mia", "rex", "sam"]):
        x = 5.4 + 0.5 * (i % 3)
        S.anim(n, (lambda n, x, i: lambda u, t: walk_to(t - 0.25 * i, 2.0, (x, -10.5 + 0.6 * i, 0), (x, -15.5 + 0.3 * i, 0), "determined", style="run"))(n, x, i))
    camlerp(S, (5.4, -18.6, 1.0), (5.5, -18.2, 1.1), (6.0, -13.0, 1.4), (6.0, -13.5, 1.4), 24, 5)


@shot(81.06, "hands", focus=["kiko", "hero"])
def s38(S):
    S.mood = "rise"; S.show("bakery", "fire", "smoke")
    row = ["k1", "mia", "kiko", "hero", "rex", "k0"]
    for i, n in enumerate(row):
        x = 4.0 + 0.72 * i
        S.anim(n, (lambda n, x: lambda u, t: stand((x, -18.4, 0), 0, "determined", t, aLs=55, aRs=55))(n, x))
    S.objanim("kiko_cloud", lambda u, t: (None, (0, 0, 0), True, (0.001,) * 3))
    S.objanim("hero_cloud", lambda u, t: (None, (0, 0, 0), True, (1.8 + 0.6 * u,) * 3))
    cloud_scale(S, ["k1", "mia", "rex", "k0"], 1.0, 0.001)
    camlerp(S, (5.8, -23.0, 1.1), (5.8, -22.5, 1.2), (5.8, -18.4, 1.9), (5.8, -18.4, 2.2), 22, 5)


# ================================================================ storm of rescue
@shot(84.08, "giant", focus=[])
def s39(S):
    S.mood = "storm"; S.show("bakery", "fire", "smoke"); S.flashes = [1.2]
    S.objanim("bigcloud", lambda u, t: ((8.0, -20.0, 12.0 - 1.5 * u), (0, 0, 0.1 * u), True))
    camlerp(S, (4.4, -13.0, 0.6), (4.5, -13.4, 0.6), (8.0, -20.0, 6.0), (8.0, -20.0, 8.0), 18, 8)


@shot(86.92, "pour", focus=["hero", "kiko"])
def s40(S):
    S.mood = "storm"; S.show("bakery", "fire", "steam")
    S.objanim("bigcloud", lambda u, t: ((8.0, -20.0, 10.5), (0, 0, 0.1), True))
    S.anim("hero", lambda u, t: stand((6.65, -18.6, 0), 180, "joy", t, aLs=150, aRs=150))
    S.anim("kiko", lambda u, t: stand((5.95, -18.6, 0), 180, "joy", t, aLs=150))
    camlerp(S, (6.3, -15.8, 0.9), (6.3, -16.0, 1.0), (6.3, -20.0, 2.4), (6.5, -20.6, 3.0), 20, 5)


@shot(88.6, "out", focus=["baker"])
def s41(S):
    S.mood = "storm"; S.show("bakery", "steam")
    S.objanim("bigcloud", lambda u, t: ((8.0, -20.0, 10.5), (0, 0, 0.1), True))
    S.anim("baker", lambda u, t: merge(stand((6.3, -20.0, 0), face_to((6.3, -20.0), (7.2, -16.8)), "shock", t), {"aLs": 40 + 100 * u, "aRs": 40 + 100 * u}))
    camlerp(S, (7.2, -16.8, 1.4), (7.2, -17.2, 1.45), (6.8, -20.5, 1.4), (6.8, -20.5, 1.5), 24, 5)


@shot(90.52, "cheer", focus=["hero", "kiko"])
def s42(S):
    S.mood = "storm"; S.show("bakery", "steam")
    S.anim("hero", lambda u, t: merge(stand((6.3, -16.6, 0), -110, "laugh", t), cheer(t)))
    S.anim("kiko", lambda u, t: merge(stand((5.5, -17.2, 0), -80, "laugh", t), cheer(t, 2)))
    for i, n in enumerate(["k0", "k1", "mia", "rex", "a0", "baker", "grandpa", "k2"]):
        x, y = 4.9 + 0.75 * (i % 4), -18.4 - 0.9 * (i // 4)
        S.anim(n, (lambda n, x, y, i: lambda u, t: merge(stand((x, y, 0), -60 - 10 * i, "joy", t + i), cheer(t, i)))(n, x, y, i))
    camlerp(S, (2.6, -15.8, 1.8), (2.9, -15.9, 1.9), (6.0, -17.6, 1.4), (6.0, -17.6, 1.4), 22, 6)


# ================================================================ 8 ending
@shot(93.46, "rain_day", focus=["k0"])
def s43(S):
    S.mood = "day"; S.show("party")
    for i, n in enumerate(["k0", "k1", "k2", "lk0", "lk1", "k3"]):
        x, y = -5.6 - 0.7 * (i % 3), -9.5 - 0.8 * i
        S.anim(n, (lambda n, x, y, i: lambda u, t: merge(stand((x, y, 0), face_to((x, y), (-3.2, -5.6)) + 25 * (i % 3 - 1), "laugh", t + i), cheer(t, i)))(n, x, y, i))
    camlerp(S, (-3.2, -5.6, 2.0), (-3.4, -6.2, 2.0), (-6.3, -11.8, 1.2), (-6.3, -11.8, 1.2), 22, 6)


@shot(96.16, "let_rain", focus=["grandpa"])
def s44(S):
    S.mood = "day"
    p = (-6.6, 5.0, 0)
    S.anim("grandpa", lambda u, t: merge(stand(p, face_to(p, (-4.4, 3.4)), "laugh", t), cheer(t)))
    S.anim("teacher", lambda u, t: merge(stand((-7.4, 6.2, 0), face_to((-7.4, 6.2), (-4.4, 3.4)), "joy", t), cheer(t, 3)))
    camlerp(S, (-4.4, 3.4, 1.4), (-4.6, 3.7, 1.5), (-6.9, 5.5, 2.0), (-6.9, 5.5, 2.0), 26, 5)


@shot(98.94, "morning", focus=["hero", "kiko"])
def s45(S):
    S.mood = "rise"
    S.anim("hero", lambda u, t: walk_to(t, 2.0, (6.9, -8.0, 0), (6.9, -5.4, 0), "happy"))
    S.anim("kiko", lambda u, t: walk_to(t, 2.0, (6.1, -8.0, 0), (6.1, -5.4, 0), "joy"))
    camlerp(S, (6.5, -1.6, 1.5), (6.5, -1.9, 1.5), (6.5, -6.2, 1.7), (6.5, -5.6, 1.7), 26, 5)


@shot(101.06, "end", focus=["hero"])
def s46(S):
    S.mood = "rise"
    p = (6.5, -5.2, 0)
    S.anim("hero", lambda u, t: merge(stand(p, 0, "happy", t), wave(t)))
    S.anim("kiko", lambda u, t: stand((5.8, -5.4, 0), 10, "joy", t))
    camlerp(S, (6.4, -7.4, 1.45), (6.3, -10.0, 2.8), look(p, 0.85, 0.3), (6.2, -5.4, 1.5), 30, 4, lens_b=22)
