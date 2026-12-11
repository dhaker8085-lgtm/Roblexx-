"""monsters.py - THE ART OF THIS VIDEO: radioactive MUTANTS from a secret lab.
Interface: see the template notes (KINDS, draw, sprite, TOPS, EYES, weye, THUMB, thumb_setup).

THIS THEME
  pup     = GLOWING RAT        (pawn)   chubby pale rat sitting up, big ears, buck teeth, green glowing veins + eyes, long tail
  prowler = TWO-HEADED HOUND   (knight) pale mutant dog, neck curving up like a knight, TWO snarling heads
  howler  = TOXIC PROPHET      (bishop) robed hooded figure with a gas mask (two glowing green lenses), toxic smoke
  brute   = MUTANT BRUTE       (rook)   hunched pale hulk, rook battlement shoulder plates, giant fists, glowing veins
  alpha   = RADIATION QUEEN    (queen)  tall pale queen, radiation-symbol crown halo, glowing eyes, toxic gown, energy hands
  silver  = LEAD PAWN          (Stockfish) heavy grey lead pawn with rivets and a worried face
"""
import math, random
import skia
from fx import *
import artkit as P
from artkit import (INKB, LW, CLAW, smooth, lin, rad, halo, box, solid, limb, base, blink_at, oval, curve, tube, at,
                    shag, strokes, claw, fang, mouth_hole)
from artkit import eye as _p_eye

AMB   = 0xFF7CFF3A   # toxic green glow
AMB_L = 0xFFDDFFC8
AMB_D = 0xFF2E9A22
P.IRIS['mut'] = [0xFFF4FFE8, 0xFFB8FF6A, 0xFF4ACC22, 0xFF185A0A]

FLESH  = [0xFFF4F6EC, 0xFFCCD4BE, 0xFF7E8A72]    # pale mutant skin: light, mid, dark
FLESH2 = [0xFFE8EADF, 0xFFB4BCA6, 0xFF6A7460]
PINK   = [0xFFFFD8DE, 0xFFF0A0B0, 0xFFB05A70]    # ears, nose, tail
ROBE   = [0xFFE6E8DA, 0xFFAEB59C, 0xFF5E6650]    # prophet robe (light so the white side reads)
METAL  = [0xFFB8C0C8, 0xFF7A848E, 0xFF3C444C]
QUEEN  = [0xFFF6F0FF, 0xFFCFC0E6, 0xFF7E6A9C]
LEAD   = [0xFFA8B0BA, 0xFF6E7682, 0xFF343A44]
BASE_C = [0xFFF2F4EC, 0xFFC4CCB8, 0xFF7A8670]

EYE_K, EYE_GLOW = 1., 0.


def eye(c, x, y, r, look=(0, 0), lid=0., tilt=1, glow=1., blink=0., brow=None):
    old = P.AMB
    P.AMB = AMB
    try: _p_eye(c, x, y, r, look, lid, tilt, glow, blink, 'mut', brow)
    finally: P.AMB = old


def weye(c, x, y, r, look, a, tilt, t, seed):
    eye(c, x, y, r * EYE_K, look, .5 + .3 * a, tilt, 1.3 + .6 * a, blink_at(t, seed) if a < .5 else 0., [FLESH[1], FLESH[2]])


def veins(c, x0, y0, x1, y1, seed, n=4, a=0.):
    """glowing green veins on mutant skin"""
    rr = random.Random(seed)
    for _ in range(n):
        x, y = rr.uniform(x0, x1), rr.uniform(y0, y1)
        pts = [(x, y)]
        sg = rr.choice((-1, 1))
        for k in range(4):
            x += rr.uniform(10, 28) * sg
            y += rr.uniform(-14, 14)
            pts.append((x, y))
        c.drawPath(smooth(pts, False, .5), paint(alpha(AMB_D, .7), 8))
        c.drawPath(smooth(pts, False, .5), paint(alpha(AMB, .75 + .25 * a), 3.5))


def goo_drip(c, x, y, ln, t, seed):
    k = (t * .6 + seed * .37) % 1.
    l = ln * (.4 + .6 * k)
    c.drawPath(smooth([(x - 7, y), (x - 5, y + l * .7), (x, y + l), (x + 5, y + l * .7), (x + 7, y)], True, .6), paint(AMB))
    c.drawPath(smooth([(x - 7, y), (x - 5, y + l * .7), (x, y + l), (x + 5, y + l * .7), (x + 7, y)], True, .6), paint(INKB, 3))


def lab_base(c, x0, x1, ring):
    base(c, x0, x1, ring, BASE_C)
    c.drawRect(skia.Rect.MakeLTRB(x0 + 40, 884, x1 - 40, 890), paint(alpha(AMB, .55)))


# ---------------------------------------------------------------- pup = GLOWING RAT
def pup(c, t, a):
    w = math.sin(t * 2.4)
    lab_base(c, 230, 770, (270, 888, 730))
    hop = 40 * a
    c.save(); c.translate(0, -hop)
    # tail curling behind
    tail = curve([(610, 840, 22), (700, 800, 18), (760, 720, 14), (740, 640, 10), (690, 610 + 10 * w, 7)], 10)
    tp, _ = tube(tail)
    solid(c, tp, PINK, 9, (-6, -4), False)
    # hind legs / feet
    for sx in (-1, 1):
        solid(c, oval(500 + sx * 120, 860, 74, 36), FLESH, LW, (-10, -6))
        for k in range(3): claw(c, 500 + sx * 120 + (k - 1) * 26 - sx * 30, 884, 90, 16, 5, CLAW, 0, 4)
    # round body (pawn belly)
    bp = oval(500, 700, 190, 182 - 16 * a)
    def bdeco():
        c.drawRect(skia.Rect.MakeLTRB(300, 510, 700, 890), lin((0, 520), (0, 880), [FLESH[0], FLESH[1], FLESH[2]]))
        c.drawOval(skia.Rect.MakeLTRB(400, 620, 600, 860), paint(0x55FFFFFF))
        veins(c, 340, 600, 660, 820, 5, 5, a)
        strokes(c, 320, 540, 680, 860, 36, 14, 3, 100, 0x40FFFFFF, 0x24000000)
    solid(c, bp, FLESH, LW, (-30, -8), True, bdeco)
    # little front paws
    for sx in (-1, 1):
        limb(c, [(500 + sx * 120, 610), (500 + sx * (150 + 30 * a), 680 - 40 * a), (500 + sx * (110 + 40 * a), 700 - 90 * a)],
             [30, 24, 18], FLESH, 9.)
        for k in range(3): claw(c, 500 + sx * (110 + 40 * a) + (k - 1) * 10, 700 - 90 * a + 10, 90, 14, 4, CLAW, 0, 4)
    # head
    hy = 430 - 10 * a
    for sx in (-1, 1):   # ears
        ex, ey = 500 + sx * 128, hy - 112
        solid(c, oval(ex, ey, 74, 80), FLESH, LW, (-10, -6))
        c.drawOval(skia.Rect.MakeLTRB(ex - 44, ey - 50, ex + 44, ey + 48), rad(ex, ey, 50, [PINK[0], PINK[1], PINK[2]]))
    hp = smooth([(500, hy - 150), (610, hy - 110), (650, hy - 20), (600, hy + 70), (540, hy + 120), (500, hy + 132),
                 (460, hy + 120), (400, hy + 70), (350, hy - 20), (390, hy - 110)], True, .9)
    def hdeco():
        c.drawRect(skia.Rect.MakeLTRB(340, hy - 160, 660, hy + 140), lin((0, hy - 150), (0, hy + 130), [FLESH[0], FLESH[1]]))
        veins(c, 400, hy - 120, 600, hy - 30, 9, 3, a)
    solid(c, hp, FLESH, LW, (-24, -10), True, hdeco)
    # glowing eyes
    r = 34 * EYE_K
    if EYE_GLOW:
        for ex in (450, 550): halo(c, ex, hy - 30, r * 3, EYE_GLOW, AMB)
    weye(c, 450, hy - 30, r, (.15, .2), a, 1, t, 11)
    weye(c, 550, hy - 30, r, (-.15, .2), a, -1, t, 12)
    # pink nose + whiskers
    c.drawOval(skia.Rect.MakeLTRB(474, hy + 64, 526, hy + 100), rad(500, hy + 76, 28, PINK))
    c.drawOval(skia.Rect.MakeLTRB(474, hy + 64, 526, hy + 100), paint(INKB, 5))
    for sx in (-1, 1):
        for k in range(3):
            c.drawLine(500 + sx * 40, hy + 92 + k * 8, 500 + sx * (150 + 10 * k), hy + 70 + k * 22 + 4 * w, paint(alpha(INKB, .8), 5))
    # mouth with two big buck teeth
    d = 10 + 40 * a
    mouth_hole(c, [(470, hy + 108), (500, hy + 116), (530, hy + 108), (522, hy + 118 + d), (478, hy + 118 + d)], hy + 108, hy + 118 + d)
    for sx in (-1, 1):
        tb = box(500 + (sx - 1) * 17 + (1 if sx > 0 else 0) * 0, hy + 108, 30, 44 + 6 * a, 6)
        solid(c, tb, [0xFFFFFCE8, 0xFFF2E4A8, 0xFFB8A060], 5, (-4, -2), False)
    c.restore()
    if a > .2:   # glow burst
        halo(c, 500, 600 - hop, 320, .25 * a, AMB)


# ---------------------------------------------------------------- prowler = TWO-HEADED HOUND
def dog_head(c, hx, hy, s, a, t, seed, flip=False, rec=True):
    c.save(); c.translate(hx, hy); c.scale(-s if flip else s, s)
    # snout points left (-x)
    skull = smooth([(40, -90), (110, -60), (120, 10), (80, 60), (0, 70), (-90, 54), (-130, 30), (-138, -4), (-110, -40), (-40, -70)], True, .8)
    def sd():
        c.drawRect(skia.Rect.MakeLTRB(-170, -100, 130, 80), lin((0, -90), (0, 70), [FLESH[0], FLESH[1], FLESH[2]]))
        veins(c, -40, -60, 90, 30, seed, 3, a)
    solid(c, skull, FLESH, LW / s, (-14, -8), True, sd)
    # ear
    solid(c, smooth([(30, -70), (90, -175), (130, -50)], True, .3), FLESH2, LW / s, (-6, -4))
    c.drawPath(smooth([(52, -72), (90, -145), (112, -62)], True, .3), paint(PINK[1]))
    # jaw (opens with act)
    ja = 14 + 26 * a
    jaw = smooth([(-150, 34), (-60, 56 + ja * .6), (40, 60), (40, 84 + ja * .4), (-80, 96 + ja), (-150, 60 + ja * .5)], True, .5)
    mouth = smooth([(-158, 22), (40, 44), (40, 70 + ja * .5), (-150, 48 + ja)], True, .3)
    c.drawPath(mouth, rad(-60, 50, 120, [0xFF5A1018, 0xFF2A0608]))
    for x, y, ln in ((-112, 30, 34 + 8 * a), (-20, 40, 30 + 8 * a), (-80, 33, 16), (-50, 36, 16)):
        fang(c, x, y, ln, 0, 12 if ln > 20 else 8)
    solid(c, jaw, FLESH2, LW / s, (-8, -4), False)
    for x in (-100, -30):
        fang(c, x, 62 + ja * .9, -(24 + 6 * a), 0, 11)
    # nose
    c.drawOval(skia.Rect.MakeLTRB(-158, -12, -116, 22), paint(0xFF2A2A2A)); c.drawCircle(-144, -4, 6, paint(0xCCFFFFFF))
    c.restore()
    ex = hx - (-1 if flip else 1) * 20 * s
    weye(c, ex, hy - 36 * s, 32 * s, (-.3 if not flip else .3, .1), a, 1, t, seed)
    if EYE_GLOW: halo(c, ex, hy - 36 * s, 70 * s, EYE_GLOW, AMB)


def prowler(c, t, a):
    w = math.sin(t * 2)
    lab_base(c, 215, 785, (262, 888, 738))
    # body chest block rising from the base, neck curving up-left (knight silhouette)
    body = smooth([(330, 890), (330, 760), (380, 640), (430, 560), (470, 470), (560, 430), (650, 470), (690, 600),
                   (700, 760), (690, 890)], True, .8)
    def bd():
        c.drawRect(skia.Rect.MakeLTRB(300, 420, 720, 900), lin((300, 0), (720, 0), [FLESH[0], FLESH[1], FLESH[2]]))
        veins(c, 380, 560, 660, 840, 23, 3, a)
        strokes(c, 340, 470, 690, 870, 40, 16, 7, 110, 0x40FFFFFF, 0x26000000)
    solid(c, body, FLESH, LW, (-26, -8), True, bd)
    # spiky mane along the back of the neck
    for k in range(5):
        x, y = 660 + k * 8, 230 + k * 50
        c.drawPath(smooth([(x - 14, y), (x + 40, y - 20 - 6 * (k % 2)), (x + 10, y + 26)], True, .2), paint(FLESH[2]))
        c.drawPath(smooth([(x - 14, y), (x + 40, y - 20 - 6 * (k % 2)), (x + 10, y + 26)], True, .2), paint(INKB, 6))
    # front legs
    for sx, xx in ((-1, 400), (1, 520)):
        limb(c, [(xx, 760), (xx - 20, 830), (xx - 30, 880)], [44, 36, 30], FLESH, 10.)
        for k in range(3): claw(c, xx - 56 + k * 18, 884, 100, 16, 5, CLAW, 0, 4)
    # two necks branching from the chest, each with its own snarling head (both face left: knight silhouette)
    lift = -20 * a
    for (bx, by), (hx, hy), wd in (((600, 520), (620, 170 + lift + 4 * w), 70), ((470, 560), (330, 390 + lift - 4 * w), 78)):
        nk = curve([(bx, by, wd), ((bx + hx) / 2 + 30, (by + hy) / 2, wd * .85), (hx + 40, hy + 30, wd * .7)], 8)
        npth, _ = tube(nk)
        def nd(npth=npth):
            bb = npth.getBounds()
            c.drawRect(bb, lin((bb.left(), 0), (bb.right(), 0), [FLESH[0], FLESH[1], FLESH[2]]))
        solid(c, npth, FLESH, LW, (-16, -8), True, nd)
    dog_head(c, 620, 170 + lift + 4 * w, .82, a, t, 21)
    dog_head(c, 330, 390 + lift - 4 * w, .95, a, t, 22)
    if a > .3:
        goo_drip(c, 230, 470, 70, t, 2)
        goo_drip(c, 330, 300, 60, t, 5)


# ---------------------------------------------------------------- howler = TOXIC PROPHET
def howler(c, t, a):
    w = math.sin(t * 1.7)
    lab_base(c, 235, 765, (280, 888, 720))
    # toxic cloud behind (grows with act)
    for k in range(7):
        ang = k / 7 * math.tau + t * .3
        rr = 260 + 60 * a
        x, y = 500 + rr * math.cos(ang) * .8, 470 + rr * math.sin(ang) * .6
        halo(c, x, y, 120 + 60 * a, .18 + .3 * a, AMB)
    # robe (bishop body)
    robe = shag([(420, 470), (580, 470), (620, 600), (650, 760), (690, 892), (310, 892), (350, 760), (380, 600)], 34,
                lambda x, y: 10 if y > 820 else 4, (0, .4), 31)
    def rd():
        c.drawRect(skia.Rect.MakeLTRB(300, 460, 700, 900), lin((300, 0), (700, 0), [ROBE[0], ROBE[1], ROBE[2]]))
        c.drawRect(skia.Rect.MakeLTRB(484, 470, 516, 892), paint(alpha(AMB_D, .8)))
        for y in (560, 700, 820):
            c.drawRect(skia.Rect.MakeLTRB(330, y, 670, y + 14), paint(alpha(0xFFFFD23C, .9)))
            c.drawRect(skia.Rect.MakeLTRB(330, y, 670, y + 14), paint(INKB, 3))
    solid(c, robe, ROBE, LW, (-24, -8), True, rd)
    # mitre hood (bishop) with a slit
    hood = smooth([(370, 480), (380, 330), (440, 180), (500, 80), (560, 180), (620, 330), (630, 480)], True, .6)
    def hd():
        c.drawRect(skia.Rect.MakeLTRB(360, 70, 640, 490), lin((0, 80), (0, 480), [ROBE[0], ROBE[1], ROBE[2]]))
        c.drawPath(smooth([(546, 116), (462, 248), (484, 266), (562, 140)], True, .3), paint(alpha(INKB, .75)))
    solid(c, hood, ROBE, LW, (-20, -8), True, hd)
    # gas mask face
    mask = smooth([(410, 300), (500, 270), (590, 300), (600, 400), (560, 460), (500, 476), (440, 460), (400, 400)], True, .8)
    solid(c, mask, [0xFF5A6452, 0xFF3A4234, 0xFF1C2218], LW, (-12, -8))
    for sx, seed in ((-1, 31), (1, 32)):   # two round glowing lenses
        ex = 500 + sx * 50
        c.drawCircle(ex, 350, 40, paint(0xFF8A9488)); c.drawCircle(ex, 350, 40, paint(INKB, 7))
        halo(c, ex, 350, 70 + 30 * a, .55 + .3 * a, AMB)
        c.drawCircle(ex, 350, 28, rad(ex, 345, 28, [0xFFF4FFE8, 0xFFB8FF6A, 0xFF4ACC22]))
        c.drawCircle(ex - 9, 340, 7, paint(0xDDFFFFFF))
        if P._rec is not None: P._rec.append((ex, 350, 28))
    # filter canister
    solid(c, oval(500, 450, 46, 40), METAL, LW, (-8, -6))
    for k in range(3): c.drawLine(470, 438 + k * 12, 530, 438 + k * 12, paint(INKB, 4))
    # arms: one holds a glowing vial up on act
    for sx in (-1, 1):
        hand = (500 + sx * lerp(190, 250, a), lerp(700, 480, a) if sx > 0 else 690)
        limb(c, [(500 + sx * 110, 520), (500 + sx * 180, 610), hand], [44, 36, 28], ROBE, 10.)
        solid(c, oval(hand[0], hand[1], 26, 24), FLESH, LW, (-6, -4))
        if sx > 0:
            vx, vy = hand
            solid(c, box(vx - 22, vy - 90, 44, 90, 14), [0xFFE8FFE0, AMB, AMB_D], 7, (-4, -2))
            c.drawRect(skia.Rect.MakeLTRB(vx - 14, vy - 108, vx + 14, vy - 88), paint(0xFF6A4A2A))
            halo(c, vx, vy - 45, 80, .4 + .4 * a, AMB)
    # smoke wisps from the filter
    for k in range(3):
        ph = (t * .5 + k / 3) % 1
        x, y = 500 + 60 * math.sin(ph * 6 + k), 450 - ph * 260
        halo(c, x, y, 40 + 60 * ph, .45 * (1 - ph), AMB)


# ---------------------------------------------------------------- brute = MUTANT BRUTE
def brute(c, t, a):
    w = math.sin(t * 2)
    lab_base(c, 200, 800, (250, 888, 750))
    # legs
    for sx in (-1, 1):
        solid(c, box(500 + sx * 120 - 70, 740, 140, 150, 40), FLESH2, LW, (-10, -6))
    # huge hunched torso (rook block)
    tor = smooth([(300, 420), (700, 420), (740, 560), (720, 760), (640, 800), (360, 800), (280, 760), (260, 560)], True, .5)
    def td():
        c.drawRect(skia.Rect.MakeLTRB(250, 400, 750, 810), lin((0, 420), (0, 800), [FLESH[0], FLESH[1], FLESH[2]]))
        c.drawPath(smooth([(420, 520), (500, 560), (580, 520)], False), paint(alpha(INKB, .5), 7))   # pecs
        c.drawLine(500, 560, 500, 760, paint(alpha(INKB, .4), 6))
        for y in (620, 680):
            c.drawLine(440, y, 560, y, paint(alpha(INKB, .35), 5))
        veins(c, 300, 440, 700, 780, 41, 4, a)
    solid(c, tor, FLESH, LW, (-30, -10), True, td)
    # rook battlement shoulder plates (metal crown on the back)
    # giant arms + fists (raised on act)
    for sx in (-1, 1):
        sh = (500 + sx * 200, 500)
        el = (500 + sx * lerp(290, 300, a), lerp(640, 420, a))
        fs = (500 + sx * lerp(270, 250, a), lerp(820, 240, a))
        limb(c, [sh, el, fs], [96, 80, 72], FLESH, 12.)
        f = oval(fs[0], fs[1], 92, 80)
        def fd(fs=fs):
            c.drawRect(skia.Rect.MakeLTRB(fs[0] - 100, fs[1] - 90, fs[0] + 100, fs[1] + 90), lin((0, fs[1] - 80), (0, fs[1] + 80), [FLESH[0], FLESH[2]]))
            for k in range(3): c.drawLine(fs[0] - 50 + k * 34, fs[1] - 60, fs[0] - 50 + k * 34, fs[1] - 10, paint(alpha(INKB, .6), 6))
        solid(c, f, FLESH, LW, (-12, -8), True, fd)
        if a > .3: halo(c, fs[0], fs[1], 140, .35 * a, AMB)
    # rook battlements: a metal crown on the back, clearly above the shoulders
    solid(c, box(300, 300, 400, 60, 10), METAL, LW, (-8, -6))
    for k in range(4):
        x = 320 + k * 112
        solid(c, box(x, 222, 74, 100, 8), METAL, LW, (-8, -6))
        c.drawCircle(x + 37, 280, 8, paint(METAL[2]))
    solid(c, oval(500, 400, 86, 74), FLESH, LW, (-12, -8))
    weye(c, 466, 394, 20, (.1, .2), a, 1, t, 41)
    weye(c, 534, 394, 20, (-.1, .2), a, -1, t, 42)
    c.drawPath(smooth([(436, 366), (490, 380)], False), paint(INKB, 9))
    c.drawPath(smooth([(564, 366), (510, 380)], False), paint(INKB, 9))
    d = 10 + 30 * a
    mouth_hole(c, [(456, 430), (544, 430), (536, 434 + d), (464, 434 + d)], 430, 434 + d)
    for k in range(4): fang(c, 466 + k * 22, 430, 12, 0, 8)


# ---------------------------------------------------------------- alpha = RADIATION QUEEN
def trefoil(c, x, y, r, col, rot=0.):
    c.save(); c.translate(x, y); c.rotate(rot)
    for k in range(3):
        a0 = -90 + k * 120 - 30
        p = skia.Path()
        p.arcTo(skia.Rect.MakeLTRB(-r, -r, r, r), a0, 60, True)
        p.arcTo(skia.Rect.MakeLTRB(-r * .3, -r * .3, r * .3, r * .3), a0 + 60, -60, False)
        p.close()
        c.drawPath(p, paint(col))
        c.drawPath(p, paint(INKB, 6))
    c.drawCircle(0, 0, r * .18, paint(col)); c.drawCircle(0, 0, r * .18, paint(INKB, 6))
    c.restore()


def alpha_(c, t, a):
    w = math.sin(t * 2)
    lab_base(c, 175, 825, (236, 888, 764))
    # radiation halo behind the head
    hx, hy = 500, 250
    halo(c, hx, hy - 10, 330, .45 + .3 * a, AMB)
    c.drawCircle(hx, hy - 10, 190, paint(0xFFFFE23C))
    c.drawCircle(hx, hy - 10, 190, paint(INKB, 9))
    trefoil(c, hx, hy - 10, 180, 0xFF1A1A1A, t * 30 * (.3 + a))
    # gown
    gown = shag([(420, 420), (580, 420), (640, 560), (700, 740), (740, 892), (260, 892), (300, 740), (360, 560)], 40,
                lambda x, y: 16 if y > 800 else 4, (0, .4), 61)
    def gd():
        c.drawRect(skia.Rect.MakeLTRB(250, 410, 750, 900), lin((250, 0), (750, 0), [QUEEN[0], QUEEN[1], QUEEN[2]]))
        veins(c, 330, 500, 670, 820, 61, 4, a)
        c.drawPath(smooth([(400, 440), (500, 520), (600, 440)], False), paint(alpha(0xFF8A40C8, .8), 14))
    solid(c, gown, QUEEN, LW, (-28, -10), True, gd)
    # arms with glowing energy hands
    for sx in (-1, 1):
        hand = (500 + sx * lerp(200, 300, a), lerp(640, 360, a))
        limb(c, [(500 + sx * 90, 450), (500 + sx * 170, 540 - 40 * a), hand], [44, 36, 28], QUEEN, 10.)
        halo(c, hand[0], hand[1], 70 + 50 * a, .6 + .3 * a, AMB)
        c.drawCircle(hand[0], hand[1], 22 + 8 * a, paint(AMB_L))
    # head
    neck = box(474, 340, 52, 80, 18)
    solid(c, neck, QUEEN, LW, (-8, -4))
    head = smooth([(500, 150), (580, 180), (610, 260), (580, 340), (500, 372), (420, 340), (390, 260), (420, 180)], True, .9)
    def hd():
        c.drawRect(skia.Rect.MakeLTRB(380, 140, 620, 380), lin((0, 150), (0, 370), [QUEEN[0], QUEEN[1]]))
        veins(c, 430, 170, 570, 230, 66, 3, a)
    solid(c, head, QUEEN, LW, (-20, -10), True, hd)
    # small crown points on top (queen)
    c.drawRRect(rrect(415, 150, 170, 26, 8), paint(0xFF6A2A8A))
    for k in range(5):
        x = 430 + k * 35
        c.drawPath(smooth([(x - 14, 170), (x, 112 - (12 if k == 2 else 0)), (x + 14, 170)], True, .1), paint(0xFFFFD23C))
        c.drawPath(smooth([(x - 14, 170), (x, 112 - (12 if k == 2 else 0)), (x + 14, 170)], True, .1), paint(INKB, 5))
        c.drawCircle(x, 110 - (12 if k == 2 else 0), 12, paint(AMB)); c.drawCircle(x, 110 - (12 if k == 2 else 0), 12, paint(INKB, 4))
    r = 30 * EYE_K
    if EYE_GLOW:
        for ex in (456, 544): halo(c, ex, 262, r * 3, EYE_GLOW, AMB)
    weye(c, 456, 262, r, (.1, .1), a, 1, t, 51)
    weye(c, 544, 262, r, (-.1, .1), a, -1, t, 52)
    for sx in (-1, 1):   # stern brows
        c.drawPath(smooth([(500 + sx * 20, 232), (500 + sx * 92, 214)], False), paint(INKB, 9))
    d = 6 + 34 * a
    mouth_hole(c, [(462, 312), (500, 318), (538, 312), (528, 320 + d), (472, 320 + d)], 312, 320 + d)
    for k in range(4): fang(c, 472 + k * 19, 314, 9 + 4 * a, 0, 7)
    c.drawPath(smooth([(462, 312), (500, 318), (538, 312)], False), paint(0xFF6A2A8A, 6))


# ---------------------------------------------------------------- silver = LEAD PAWN (Stockfish)
def silver(c, t, a):
    base(c, 245, 755, (282, 888, 718), LEAD)
    cone = smooth([(440, 560), (560, 560), (590, 660), (630, 790), (676, 898), (324, 898), (370, 790), (410, 660)], True, .6)
    def sh():
        c.drawRect(skia.Rect.MakeLTRB(310, 545, 690, 910), lin((310, 0), (690, 0), [LEAD[0], LEAD[1], LEAD[2]]))
        for x, y in ((400, 700), (600, 700), (370, 820), (630, 820), (500, 640)):
            c.drawCircle(x, y, 10, paint(LEAD[2])); c.drawCircle(x - 3, y - 3, 4, paint(0x88FFFFFF))
        c.drawLine(360, 760, 640, 760, paint(alpha(INKB, .5), 6))
    solid(c, cone, LEAD, LW, (-28, -8), True, sh)
    solid(c, box(330, 520, 340, 64, 30), LEAD, LW, (-20, -8))
    hd = oval(500, 382, 150, 150)
    def hdeco():
        c.drawOval(skia.Rect.MakeXYWH(400, 272, 80, 60), paint(0x88FFFFFF))
    solid(c, hd, LEAD, LW, (-28, -12), True, hdeco)
    label(c, 'Pb', 500, 860, 60, 0xFF1E242C, 'black', 'c')
    for sx in (-1, 1):
        x_ = 500 + sx * 52
        c.drawCircle(x_, 394, 20, paint(INKB))
        c.drawCircle(x_ - 6, 388, 6, paint(0xFFFFFFFF))
        c.drawLine(x_ - 28 * sx, 354, x_ + 18 * sx, 366, paint(INKB, 11))
    c.drawPath(smooth([(470, 452), (500, 466), (530, 452)], False), paint(INKB, 9))
    # sweat drop
    ph = (t * .8) % 1
    dp = smooth([(620, 300 + 60 * ph), (634, 330 + 60 * ph), (620, 344 + 60 * ph), (606, 330 + 60 * ph)], True, .6)
    c.drawPath(dp, paint(alpha(0xFFBFE8FF, .9))); c.drawPath(dp, paint(alpha(INKB, .9), 4))


# ---------------------------------------------------------------- public interface
KINDS = ('pup', 'prowler', 'howler', 'brute', 'alpha', 'silver')
FUNCS = dict(pup=pup, prowler=prowler, howler=howler, brute=brute, alpha=alpha_, silver=silver)
TOPS = dict(pup=250, prowler=10, howler=80, brute=215, alpha=-110, silver=230)
draw, sprite, EYES = P.monster_api(FUNCS, TOPS)

# the thumbnail: the two-headed hound (pale) bites the black queen
THUMB = dict(kind='prowler', h=800, act=.9, flip=True, mouth=(.30, -.55), whiten=0., accent=0xFF7CFF3A)


def thumb_setup():
    global EYE_K, EYE_GLOW
    EYE_K, EYE_GLOW = 1.2, .5


if __name__ == '__main__':
    import os
    os.makedirs('tmp', exist_ok=True)
    P.test_sheet(draw, KINDS, 'tmp/monsters.png')
    print('drawn tmp/monsters.png')
