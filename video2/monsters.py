"""monsters.py - THE ART OF THIS VIDEO: "Chess, But My Pieces Are SHARKS...".
The engine only uses the interface below (see README_ENGINE.md); everything else is free.

INTERFACE (used by engine.py, render.py, make_thumbs.py, check.py)
  KINDS = ('pup', 'prowler', 'howler', 'brute', 'alpha', 'silver')
  draw(c, kind, x, yb, h, t, act=0., flip=False), sprite(kind, t, act=0., px=300), TOPS, EYES, weye(...), THUMB, thumb_setup()
  python monsters.py  -> tmp/monsters.png

THIS THEME (every shark bursts up out of a swirl of water on the chess base)
  pup     = SPINNER SHARK  (pawn)   small, slim, leaping straight up with spin lines, black-tipped fins
  prowler = HAMMERHEAD     (knight) S-curved body like a knight, the wide T-shaped hammer head, eyes on the tips
  howler  = GREAT WHITE    (bishop) tall vertical breach, pointed snout up, grey back, huge open jaws
  brute   = TIGER SHARK    (rook)   wide heavy body lying across the base, dark tiger stripes, blunt square snout
  alpha   = THE MEGALODON  (queen)  the biggest, rears up with a gigantic jaw, scars, a gold crown on its head
  silver  = SAND PAWN      (Stockfish) black pawn standing on a little sand island with a palm tree, worried face
"""
import math, random
import skia
from fx import *
import artkit as P
from artkit import (INKB, IVORY, LW, GOLD, smooth, lin, rad, halo, box, solid, limb, base,
                    blink_at, twitch, rot, oval, strokes, fang, mouth_hole, claw_marks)
from artkit import eye as _p_eye

# glow colour of this theme: blood red (eyes + the claw marks of every power hit)
AMB, AMB_L, AMB_D = 0xFFFF3B4A, 0xFFFFC2C8, 0xFF9A0E1E
P.AMB, P.AMB_L, P.AMB_D = AMB, AMB_L, AMB_D
P.IRIS['shark'] = [0xFFFFE8EA, 0xFFFF6A78, 0xFFD0182E, 0xFF5A0610]

# ---- palette (my side is LIGHT) ------------------------------------
SPIN  = [0xFFFFFFFF, 0xFFE4ECF4, 0xFF94A6BA]     # spinner: white with a blue-grey back
HAMM  = [0xFFFBF6EC, 0xFFE2D6C0, 0xFF9C8C70]     # hammerhead: warm ivory
GW    = [0xFFFFFFFF, 0xFFE8EDF2, 0xFF98A2AE]     # great white
GW_B  = [0xFF9AA4B4, 0xFF6E7888, 0xFF3E4656]     # its grey back
TIG   = [0xFFFFF8EA, 0xFFE8DCC2, 0xFFA08C68]     # tiger shark: cream
STRIPE = 0xB04A3A28
MEG   = [0xFFFAF6FF, 0xFFDCD2F0, 0xFF8A7CA8]     # megalodon: lavender white
MEG_B = [0xFFC0A8EC, 0xFF8E70C8, 0xFF54388C]
TIP   = 0xFF2A2E38                                # black fin tips
WATER = [0xFFE8FBFF, 0xFF7FD6F0, 0xFF1E86B0]
SAND  = [0xFFFFF0C8, 0xFFF2C46A, 0xFFB08436]
PALM  = [0xFF9CE06A, 0xFF4FA83A, 0xFF22601E]
MOUTH_IN = [0xFF5A0610, 0xFFB01428, 0xFFE8505E]

# thumbnail-only switches (the video art never changes them)
EYE_K = 1.
TEETH_K = 1.
HOWL_ANG = -82


def eye(c, x, y, r, look=(0, 0), lid=0., tilt=1, glow=1., blink=0., style=None, brow=None):
    """artkit.eye with the red shark iris"""
    _p_eye(c, x, y, r * EYE_K, look, lid, tilt, glow, blink, style or 'shark', brow)


def weye(c, x, y, r, look, a, tilt, t, seed):
    """a glowing red shark eye (render.py: eyes glowing in the dark)"""
    eye(c, x, y, r, look, .55 + .3 * a, tilt, 1.3 + .6 * a, blink_at(t, seed), 'shark', [0xFFE8EDF2, 0xFF98A2AE])


# ---------------------------------------------------------------- shared shark parts
def splash(c, t, x0=230, x1=770, y=905, seed=1, big=1.):
    """the swirl of sea water the shark bursts out of (sits on the chess base)"""
    w = x1 - x0
    body = skia.Path()
    body.moveTo(x0, y + 40)
    n = 9
    for k in range(n + 1):
        u = k / n
        xx = x0 + w * u
        hh = (70 + 40 * math.sin(k * 1.9 + seed)) * big * (1 - abs(u - .5) * 1.1)
        yy = y - hh - 8 * math.sin(t * 3 + k)
        if k == 0: body.lineTo(xx, yy)
        else:
            px = x0 + w * (k - .5) / n
            body.quadTo(px, yy + 34 * big, xx, yy)
    body.lineTo(x1, y + 40)
    body.close()
    solid(c, body, WATER, 9, (-14, -6), True)
    for k in range(5):                                      # flying drops
        ph = (t * .8 + k / 5 + seed * .13) % 1
        dx = (k - 2) * w * .22
        xx, yy = 500 + dx * (1 + ph * .4), y - 110 * big - 140 * big * math.sin(ph * math.pi)
        r = 14 * big * (1 - ph * .5)
        c.drawCircle(xx, yy, r + 6, paint(INKB))
        c.drawCircle(xx, yy, r, paint(WATER[0]))
    for k in range(3):                                      # foam curls
        c.drawPath(smooth([(x0 + w * (.18 + .3 * k), y - 20), (x0 + w * (.25 + .3 * k), y - 52), (x0 + w * (.32 + .3 * k), y - 24)], False),
                   paint(0xCCFFFFFF, 8))


def shark(c, L, H, cols, back=None, t=0., a=0., head='point', tip=None, stripes=0, scars=0, seed=1, eye_r=None, gill=True,
          fin_k=1., jaw_k=1.):
    """a side-view shark in local coordinates: tail at x=0, snout at x=L, centre line y=0 (y down).
    a = jaw opening 0..1. head = 'point' | 'blunt' | 'hammer'. Returns the eye position (local)."""
    op = (.22 + .55 * a) * jaw_k                              # how far the lower jaw drops (fraction of H)
    sw = math.sin(t * 3.1 + seed) * .04                     # small tail swing
    def fin(pts, col=None):
        p = smooth(pts, True, .55)
        def tipdeco():
            q = skia.Path()
            a_, b_, c_ = pts[1], pts[0], pts[2]
            q.moveTo(a_[0] + (a_[0] - b_[0]) * .2, a_[1] + (a_[1] - b_[1]) * .2)
            q.lineTo(lerp(a_[0], b_[0], .42), lerp(a_[1], b_[1], .42))
            q.lineTo(lerp(a_[0], c_[0], .42), lerp(a_[1], c_[1], .42))
            q.close()
            c.drawPath(q, paint(tip))
        solid(c, p, back or cols, LW, (-10, -6), True, tipdeco if tip and col else None)
    # tail fin (behind)
    tail = [(.05 * L, -.08 * H), (-.20 * L, (-.95 + sw) * H), (-.10 * L, -.05 * H), (-.16 * L, (.62 + sw) * H), (.04 * L, .1 * H)]
    fin(tail, tip)
    # far pectoral fin
    fin([(.60 * L, .30 * H), (.44 * L, .95 * H * fin_k), (.52 * L, .36 * H)])
    # dorsal fin
    fin([(.56 * L, -.40 * H), (.40 * L, -1.15 * H * fin_k), (.30 * L, -.38 * H)], tip)
    # lower jaw (drawn before the head so the head overlaps it)
    if head == 'hammer':
        jx = .86
    else:
        jx = .80 if head == 'point' else .88
    # body
    snout = {'point': [(.86 * L, -.20 * H), (1.0 * L, -.02 * H), (.97 * L, .10 * H)],
             'blunt': [(.90 * L, -.30 * H), (1.0 * L, -.12 * H), (1.0 * L, .10 * H)],
             'hammer': [(.86 * L, -.24 * H), (.97 * L, -.12 * H), (.97 * L, .10 * H)]}[head]
    pts = [(.02 * L, -.06 * H), (.25 * L, -.30 * H), (.55 * L, -.46 * H), (.75 * L, -.40 * H)] + snout + \
          [(.80 * L, .20 * H), (.62 * L, .44 * H), (.30 * L, .34 * H), (.04 * L, .08 * H)]
    bd = smooth(pts, True, .9)
    def deco():
        if back:                                            # darker back, light belly (countershading)
            bk = smooth([(0, -.6 * H), (L * 1.1, -.6 * H), (L * 1.1, -.06 * H), (.7 * L, .02 * H), (.35 * L, .06 * H), (0, .02 * H)], True, .5)
            c.drawPath(bk, lin((0, -.5 * H), (0, .05 * H), back))
        for k in range(stripes):                            # tiger stripes
            x = (.14 + .1 * k) * L
            c.drawPath(smooth([(x, -.5 * H), (x + .035 * L, -.25 * H), (x - .01 * L, -.02 * H)], False), paint(STRIPE, .045 * L))
        rnd = random.Random(seed)
        for k in range(scars):                              # old fight scars
            x, y = rnd.uniform(.3, .7) * L, rnd.uniform(-.3, .1) * H
            c.drawLine(x, y, x + .08 * L, y + .1 * H, paint(0x904A3A5A, 7))
            for q in range(3):
                u = (q + 1) / 4
                c.drawLine(x + .08 * L * u - 8, y + .1 * H * u + 6, x + .08 * L * u + 8, y + .1 * H * u - 6, paint(0x904A3A5A, 5))
        if gill:
            for k in range(4):
                x = (.66 + .035 * k) * L
                c.drawPath(smooth([(x, -.16 * H), (x - .02 * L, .02 * H), (x, .2 * H)], False), paint(0x803A3A4A, 6))
    solid(c, bd, cols, LW, (-18, -8), True, deco)
    jaw = smooth([(.60 * L, .20 * H), (jx * L, (.14 + op) * H), ((jx + .1) * L, (.10 + op * 1.15) * H),
                  ((jx + .06) * L, (.30 + op) * H), (.64 * L, .42 * H)], True, .6)
    solid(c, jaw, cols, LW, (-10, -6), True)
    # the hammer
    ey = None
    if head == 'hammer':
        hm = smooth([(.80 * L, -.30 * H), (.84 * L, -1.15 * H), (.90 * L, -1.40 * H), (.98 * L, -1.42 * H), (1.03 * L, -1.20 * H),
                     (1.01 * L, -.20 * H), (1.03 * L, .70 * H), (.98 * L, .92 * H), (.90 * L, .90 * H), (.84 * L, .66 * H), (.80 * L, .10 * H)], True, .7)
        solid(c, hm, cols, LW, (-12, -6), True)
        ey = [(.95 * L, -1.22 * H), (.95 * L, .72 * H)]
    # the open mouth with rows of teeth
    tipx = {'point': .97, 'blunt': 1.0, 'hammer': .99}[head] * L
    m = [(tipx - .03 * L, .10 * H), (.64 * L, .24 * H), ((jx + .08) * L, (.13 + op * 1.1) * H)]
    mh = smooth(m, True, .3)
    c.drawPath(mh, paint(INKB, LW * 2))
    c.drawPath(mh, lin((0, .1 * H), (0, (.2 + op) * H), MOUTH_IN))
    nt = 6
    tw = .055 * L * TEETH_K
    for k in range(nt):                                     # top teeth point down, bottom teeth point up
        u = (k + .5) / nt
        x0, y0 = lerp(m[0][0], m[1][0], u), lerp(m[0][1], m[1][1], u)
        tt = skia.Path()
        tt.moveTo(x0 - tw * .5, y0 - 2); tt.lineTo(x0 + tw * .5, y0 - 2); tt.lineTo(x0, y0 + tw * 1.25); tt.close()
        c.drawPath(tt, paint(INKB, 5)); c.drawPath(tt, paint(0xFFFFFFFF))
        x1, y1 = lerp(m[2][0], m[1][0], u), lerp(m[2][1], m[1][1], u)
        if op > .1:
            tt = skia.Path()
            tt.moveTo(x1 - tw * .5, y1 + 2); tt.lineTo(x1 + tw * .5, y1 + 2); tt.lineTo(x1, y1 - tw * 1.15); tt.close()
            c.drawPath(tt, paint(INKB, 5)); c.drawPath(tt, paint(0xFFF4EEE0))
    # the eye(s)
    r = eye_r or .055 * L
    if ey:
        for (ex, eyy) in ey: eye(c, ex, eyy, r, (.6, 0), .55 + .3 * a, 1, 1., 0. if a > .5 else blink_at(t, seed), None, [cols[0], cols[2]])
        return ey[0]
    ex, eyy = (.80 if head == 'point' else .84) * L, -.12 * H
    eye(c, ex, eyy, r, (.6, .1), .6 + .3 * a, 1, 1., 0. if a > .5 else blink_at(t, seed), None, [(back or cols)[0], (back or cols)[2]])
    return ex, eyy


def place(c, x, y, ang, s=1., flip=False, clip=915):
    c.save()
    if clip: c.clipRect(skia.Rect.MakeLTRB(-600, -600, 1600, clip))   # the part under the water is hidden
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(-s if flip else s, s)


# ---------------------------------------------------------------- pup = SPINNER SHARK
def pup(c, t, a):
    """pawn: a small slim spinner shark leaping straight up out of the water, spin lines; act = higher, jaws wide"""
    base(c, 250, 750, (285, 888, 715), SPIN)
    up = 60 * a
    for k in range(3):                                      # spin arcs around it
        r_ = 150 + 55 * k
        c.drawArc(skia.Rect.MakeXYWH(500 - r_, 640 - up - r_ * .55, 2 * r_, r_ * 1.1), 200 + 40 * k + 90 * math.sin(t * 2 + k), 120, False,
                  paint(alpha(0xFF9FE8FF, .9 - .2 * k), 14))
    place(c, 360, 900 - up, -40)
    shark(c, 400, 160, SPIN, None, t, a, 'point', TIP, seed=1, eye_r=28)
    c.restore(); c.restore()
    splash(c, t, 250, 750, 905, 1, .8)


# ---------------------------------------------------------------- prowler = HAMMERHEAD
def prowler(c, t, a):
    """knight: an S-curved hammerhead rising like a knight's horse head; act = lunges forward, jaws open"""
    base(c, 240, 760, (280, 888, 720), HAMM)
    lean = 8 * a
    place(c, 350, 990, -60 + lean)
    shark(c, 760, 220, HAMM, None, t, a, 'hammer', seed=2, eye_r=34, fin_k=.8)
    c.restore(); c.restore()
    splash(c, t, 240, 760, 905, 2, .9)


# ---------------------------------------------------------------- howler = GREAT WHITE
def howler(c, t, a):
    """bishop: a tall great white breaching straight up, pointed snout high, grey back; act = jaws wide, eyes blazing"""
    base(c, 240, 760, (280, 888, 720), GW)
    halo(c, 520, 330, 260, .25 + .3 * a)
    place(c, 530, 1000, HOWL_ANG)
    shark(c, 960, 330, GW, GW_B, t, a, 'point', seed=3, eye_r=44)
    c.restore(); c.restore()
    splash(c, t, 240, 760, 905, 3, 1.)


# ---------------------------------------------------------------- brute = TIGER SHARK
def brute(c, t, a):
    """rook: a wide heavy tiger shark lying across the base, stripes, blunt snout; act = rams forward, jaws open"""
    base(c, 200, 800, (250, 888, 750), TIG)
    dx = 30 * a
    place(c, 290 + dx, 800, -10, .9)
    shark(c, 500, 240, TIG, None, t, a, 'blunt', stripes=5, seed=4, eye_r=34, fin_k=.75)
    c.restore(); c.restore()
    splash(c, t, 200, 800, 905, 4, 1.)


# ---------------------------------------------------------------- alpha = THE MEGALODON
def alpha_(c, t, a):
    """queen: the gigantic Megalodon rearing up, gaping jaw, scars and a gold crown; act = jaws even wider"""
    base(c, 210, 790, (255, 888, 745), MEG)
    halo(c, 520, 300, 330, .35 + .3 * a, 0xFFC77DFF)
    place(c, 470, 1020, -72)
    ex, ey = shark(c, 900, 470, MEG, MEG_B, t, .25 + .75 * a, 'point', scars=3, seed=5, eye_r=48, jaw_k=1.1)
    # the crown on its head, kept upright
    c.save()
    c.translate(.62 * 900, -.50 * 470)
    c.rotate(72)
    c.scale(1.4, 1.4)
    cr = skia.Path()
    pts = [(-90, 10), (-100, -90), (-50, -38), (0, -120), (50, -38), (100, -90), (90, 10)]
    cr.addPoly([skia.Point(*p) for p in pts], True)
    solid(c, cr, [0xFFFFF0A8, 0xFFFFC93C, 0xFFB07A10], LW, (-8, -6), True)
    for px, py in ((-100, -96), (0, -126), (100, -96)):
        c.drawCircle(px, py, 16, paint(INKB))
        c.drawCircle(px, py, 11, paint(0xFFFF4A5A))
    c.restore()
    c.restore(); c.restore()
    splash(c, t, 210, 790, 905, 5, 1.1)


# ---------------------------------------------------------------- silver = SAND PAWN (Stockfish)
def silver(c, t, a):
    """Stockfish's pawn in the final battle: a black pawn standing on a little sand island with a palm tree"""
    pul = .5 + .5 * math.sin(t * 2.6)
    halo(c, 500, 600, 330, .3 + .12 * pul, SAND[1])
    isl = smooth([(170, 960), (260, 880), (500, 850), (740, 880), (830, 960), (500, 990)], True, .8)
    solid(c, isl, SAND, LW, (-14, -6), True)
    base(c, 285, 715, (320, 870, 680), P.BLACK)
    cone = smooth([(445, 580), (555, 580), (585, 670), (620, 780), (650, 870), (350, 870), (380, 780), (415, 670)], True, .6)
    solid(c, cone, P.BLACK, LW, (-28, -8), True)
    solid(c, box(340, 540, 320, 60, 28), P.BLACK, LW, (-20, -8))
    solid(c, oval(500, 410, 140, 140), P.BLACK, LW, (-28, -12), True)
    for sx in (-1, 1):                                      # worried face
        x_ = 500 + sx * 50
        c.drawCircle(x_, 420, 23, paint(0xFFFFFFFF))
        c.drawCircle(x_ + sx * 2, 424, 11, paint(INKB))
        c.drawLine(x_ - 26 * sx, 378, x_ + 18 * sx, 390, paint(0xFFE6E2EE, 10))
    c.drawPath(smooth([(468, 478), (500, 466), (532, 478)], False), paint(0xFFE6E2EE, 9))
    # a little palm tree on the island
    sw = 4 * math.sin(t * 1.7)
    trunk = [(745, 900), (760, 780), (790, 660), (815 + sw, 560)]
    limb(c, trunk, [20, 17, 14, 12], [0xFFE0B070, 0xFFB07C3A, 0xFF6A4418], 8)
    tx, ty = 815 + sw, 560
    for ang, ln in ((-160, 170), (-120, 150), (-60, 150), (-20, 170), (-95, 120)):
        r_ = math.radians(ang + sw)
        p = smooth([(tx, ty), (tx + math.cos(r_) * ln * .55, ty + math.sin(r_) * ln * .55 - 30), (tx + math.cos(r_) * ln, ty + math.sin(r_) * ln + 40),
                    (tx + math.cos(r_) * ln * .5, ty + math.sin(r_) * ln * .5 + 10)], True, .6)
        solid(c, p, PALM, 8, (-6, -4), False)
    c.drawCircle(tx - 10, ty + 12, 16, paint(INKB)); c.drawCircle(tx - 10, ty + 12, 11, paint(0xFF7A4A1C))
    c.drawCircle(tx + 14, ty + 18, 16, paint(INKB)); c.drawCircle(tx + 14, ty + 18, 11, paint(0xFF7A4A1C))


# ---------------------------------------------------------------- public interface
KINDS = ('pup', 'prowler', 'howler', 'brute', 'alpha', 'silver')
FUNCS = dict(pup=pup, prowler=prowler, howler=howler, brute=brute, alpha=alpha_, silver=silver)
TOPS = dict(pup=400, prowler=140, howler=30, brute=420, alpha=20, silver=260)
draw, sprite, EYES = P.monster_api(FUNCS, TOPS)

# the thumbnail: the white great white bites the black queen
THUMB = dict(kind='howler', h=820, act=.8, flip=True, mouth=(.47, -.64), whiten=0., accent=0xFFFF3B4A)


def thumb_setup():
    """thumbnail-only look: bigger eyes and teeth"""
    global EYE_K, TEETH_K, HOWL_ANG
    EYE_K, TEETH_K, HOWL_ANG = 1.2, 1.25, -62


if __name__ == '__main__':
    import os
    os.makedirs('tmp', exist_ok=True)
    P.test_sheet(draw, KINDS, 'tmp/monsters.png')
    print('drawn tmp/monsters.png')
