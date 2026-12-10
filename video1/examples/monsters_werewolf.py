"""EXAMPLE monsters.py for a werewolf video (copy to monsters.py together with examples/theme_werewolf.py).
Same interface as the template's monsters.py (see its docstring). Every werewolf is a white stone chess piece bursting
into a werewolf: cracked ivory stone below, dark shaggy fur, glowing yellow eyes and fangs above.
  pup = PUP (pawn)   prowler = PROWLER (knight)   howler = HOWLER (bishop)   brute = BRUTE (rook)
  alpha = THE ALPHA (queen)   silver = Stockfish's SILVER pawns (the weakness)
  python monsters.py  -> tmp/monsters.png
"""
import math, random
import skia
from fx import *
import artkit as P
from artkit import (INKB, IVORY, LW, GOLD, CLAW, CRACK, smooth, lin, rad, halo, box, solid, limb, cracks, base, blink_at, twitch,
                       rot, moved, oval, ellipse_pts, curve, tube, at, edge, shag, strokes, claw, fang, tuft, eye, mouth_hole, claw_marks, AMB, AMB_L, AMB_D)

FUR = [0xFF9C8878, 0xFF5E4C3E, 0xFF2C221B]          # werewolf fur: light, mid, dark
FUR_D = [0xFF6A5848, 0xFF3E3128, 0xFF1C1511]
TAN = [0xFFF0DCBC, 0xFFCDAE84, 0xFF8E6E4A]          # muzzle, chest, belly
SKIN = [0xFF9A8A88, 0xFF6A5A58, 0xFF3A2E2E]          # nose and pads
SILV = [0xFFFFFFFF, 0xFFD6DCE6, 0xFF8C96A8]          # Stockfish's silver
SILV_D = [0xFFC8D0DC, 0xFF8E98AA, 0xFF4E5666]
P.IRIS['wolf'] = [0xFFFFFFE6, 0xFFFFF04A, 0xFFFFA41A, 0xFFB4300C]


def weye(c, x, y, r, look, a, tilt, t, seed):
    eye(c, x, y, r, look, .58 + .3 * a, tilt, 1.4 + .8 * a, blink_at(t, seed), 'wolf', [FUR[1], FUR[2]])


def stone_cracks(c, x0, x1, y0, y1, seed=1, n=4):
    """fur bursting through cracked white stone: jagged crack lines with fur peeking out"""
    r = random.Random(seed)
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        pts = [(x, y)]
        for k in range(3):
            x += r.uniform(-34, 34)
            y += r.uniform(18, 40)
            pts.append((x, y))
        c.drawPath(smooth(pts, False, 0.), paint(FUR[2], 11))
        c.drawPath(smooth(pts, False, 0.), paint(CRACK, 4))


# ---------------------------------------------------------------- the werewolf head (front view, wolf-head frame: eyes at y 318)
def head(c, t, a, seed=1, howl=0.):
    """a: snarl (0..1). howl: mouth opens tall and round, eyes squint"""
    w = math.sin(t * 2 + seed)
    for sx in (-1, 1):                      # tall pointed ears, flattened back when it snarls
        c.save()
        c.rotate(sx * (24 * a + 6 * twitch(t, seed + sx)), 500 + sx * 110, 216)
        b0, tip, b1 = (500 + sx * 54, 200), (500 + sx * 150, 34), (500 + sx * 176, 250)
        ear = shag([b0, (lerp(b0[0], tip[0], .5) - sx * 10, lerp(b0[1], tip[1], .5)), tip, (lerp(b1[0], tip[0], .5) + sx * 22, lerp(b1[1], tip[1], .5)), b1],
                   14, 9, (0, 0), seed + 3 + sx, .3)
        solid(c, ear, FUR, LW, (-10, -10), True)
        inn = smooth([(500 + sx * 80, 204), (500 + sx * 142, 80), (500 + sx * 150, 226)], True, .5)
        c.drawPath(inn, paint(INKB, 9))
        c.drawPath(inn, lin((0, 90), (0, 230), [0xFF5A3A3A, 0xFF9A6A64]))
        c.restore()
    # wild shaggy head with big cheek tufts
    hd = shag([(500, 160), (596, 172), (672, 230), (712, 318), (722, 400), (676, 468), (590, 508), (500, 518), (410, 508), (324, 468), (278, 400),
               (288, 318), (328, 230), (404, 172)], 40, lambda x, y: (36 if abs(x - 500) > 120 and y > 300 else 14) * (1 + .3 * a), (0, .35), seed + 11, .35)

    def hdeco():
        c.drawRect(skia.Rect.MakeLTRB(260, 140, 740, 530), lin((0, 150), (0, 520), [FUR[0], FUR[1], FUR_D[1]]))
        strokes(c, 300, 170, 700, 500, 44, 16, seed + 12, 100, 0x30FFFFFF, 0x30000000)
        # dark brow ridge (an angry V)
        for sx in (-1, 1):
            c.drawPath(smooth([(500 + sx * 18, 300), (500 + sx * 84, 262), (500 + sx * 150, 268), (500 + sx * 120, 286), (500 + sx * 60, 300)], True, .6),
                       paint(alpha(FUR_D[2], .85)))
        # a scar over the right eye
        for k in range(3): c.drawLine(596 + k * 16, 250, 576 + k * 16, 372, paint(0xFFB46A6A, 7))
    solid(c, hd, FUR, LW, (-26, -14), True, hdeco)
    # muzzle and the snarling mouth
    d = (26 + 66 * a) * (1 - howl) + 150 * howl
    wd = 1 + .25 * howl
    L = SNOUT
    if d > 2:
        mouth_hole(c, [(500 - 60 * wd, 440 + L), (500, 450 + L), (500 + 60 * wd, 440 + L), (500 + 74 * wd, 466 + d * .45 + L), (500 + 40 * wd, 492 + d + L),
                       (500, 502 + d + L), (500 - 40 * wd, 492 + d + L), (500 - 74 * wd, 466 + d * .45 + L)], 440 + L, 502 + d + L)
        c.drawOval(skia.Rect.MakeLTRB(462, 470 + d * .8 + L, 538, 498 + d * .8 + L), paint(0xFFFF7E96))
        for sx in (-1, 1): fang(c, 500 + sx * 36 * wd, 486 + d + L, -(30 + 16 * a), sx * 3, 11)
    chin = smooth(moved([(446, 452), (554, 452), (560, 478), (500, 504), (440, 478)], 0, d + L), True, .8)
    solid(c, chin, TAN, 12, (-8, -8))
    mz = smooth([(440, 338), (500, 326), (560, 338), (600, 392), (590, 446), (500, 462), (410, 446), (400, 392)], True, .8) if not L else         smooth([(462, 300), (500, 290), (538, 300), (572, 380), (598, 430 + L), (566, 468 + L), (500, 480 + L), (434, 468 + L), (402, 430 + L), (428, 380)], True, .7)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 380, 1000, 1100))
    c.drawPath(mz, paint(INKB, LW * 2))
    c.restore()
    c.drawPath(mz, lin((0, 326), (0, 462 + L), [TAN[0], TAN[1], TAN[2]]))
    c.save()
    c.clipPath(mz, doAntiAlias=True)
    c.drawPath(smooth([(470, 290), (530, 290), (522 + L * .1, 372 + L * .8), (478 - L * .1, 372 + L * .8)], True), paint(alpha(FUR[1], .85)))
    for sx in (-1, 1):
        for k in range(3): c.drawCircle(500 + sx * (42 + k * 16), 418 + k * 4 - (k == 1) * 10 + L, 4, paint(0x885A4A40))
    for k in range(3):        # snout wrinkles of the snarl
        c.drawPath(smooth([(472 - k * 4, 352 + k * 9), (500, 348 + k * 9), (528 + k * 4, 352 + k * 9)], False), paint(alpha(INKB, .35 + .3 * a), 5))
    c.restore()
    if d > 2:                  # upper fangs over the lip
        for x in (478, 500, 522): fang(c, x, 452 + L, 12 + 8 * a, 0, 7)
        for sx in (-1, 1): fang(c, 500 + sx * 40 * wd, 448 + L, (46 + 26 * a) * FANG_K, -sx * 4, 13 * FANG_K ** .5)
        if DROOL:
            for sx, ln in ((-1, 70), (1, 46), (0, 90)):
                x0 = 500 + sx * 40 * wd
                q = smooth([(x0 - 4, 470 + L), (x0 + 3, 470 + L + ln * .5), (x0, 470 + L + ln), (x0 - 6, 470 + L + ln * .5)], True, .6)
                c.drawPath(q, paint(0xAAFFFFFF))
                c.drawCircle(x0, 470 + L + ln, 7, paint(0xCCFFFFFF))
    ns = smooth([(458, 364), (542, 364), (536, 392), (500, 412), (464, 392)], True, .8)
    if L: ns.offset(0, L)
    c.drawPath(ns, paint(INKB, 12))
    c.drawPath(ns, lin((0, 364 + L), (0, 412 + L), [0xFF4E4654, 0xFF1E1822]))
    c.drawOval(skia.Rect.MakeXYWH(476, 370 + L, 28, 11), paint(0x88FFFFFF))
    r = 36 * EYE_K
    if EYE_GLOW:
        for ex in (424, 576):
            halo(c, ex, 318, r * 3.4, EYE_GLOW, 0xFFFFD23A)
            halo(c, ex, 318, r * 1.9, EYE_GLOW, 0xFFFFF4A0)
    weye(c, 424, 318, r, (.3, .2), a + howl, 1, t, seed + 1)
    weye(c, 576, 318, r, (-.3, .2), a + howl, -1, t, seed + 1)


def furry(pts, n, amp, seed, flow=(0, .4)):
    return shag(pts, n, amp, flow, seed, .3)


def wpaw(c, x, y, r, ang, cl, spread=1.):
    """a big werewolf hand with long claws pointing towards ang (degrees)"""
    c.save()
    c.translate(x, y)
    c.rotate(ang + 90)
    for k in range(4):
        u = (k - 1.5) / 1.5
        claw(c, u * r * .7, -r * .7 + abs(u) * r * .2, -90 + u * 18 * spread, cl * (1 - .1 * abs(u)), r * .18, CLAW, .2, 8)
    pw = furry([(-r, .1 * r), (-r * .9, -r * .7), (0, -r * 1.02), (r * .9, -r * .7), (r, .1 * r), (r * .7, r * .9), (0, r * 1.05), (-r * .7, r * .9)], 16, r * .16, 41)
    solid(c, pw, FUR, 12, (-10, -10), True, lambda: c.drawOval(skia.Rect.MakeLTRB(-r * .5, -r * .1, r * .5, r * .6), lin((0, 0), (0, r * .6), SKIN)))
    c.restore()


# ---------------------------------------------------------------- the werewolves
def pup(c, t, a):
    """pawn: a werewolf pup crouching on the pawn's stone base; its round head is the pawn's ball, the shaggy ruff the collar"""
    w = math.sin(t * 2)
    base(c, 225, 775, (262, 888, 738))
    c.drawOval(skia.Rect.MakeLTRB(282, 870, 718, 906), paint(0x3A20102A))
    sw = math.sin(t * 3) * 7
    tp, S = tube(curve([(600, 898, 30), (706, 914, 40), (786, 888, 42), (820, 830 + sw * .3, 34), (806 + sw * .4, 770 + sw, 14)], 8))
    solid(c, shag(edge(S), 26, 14, (0, 0), 3, .3, True), FUR, 13, (-12, -12), True)
    # chest: the pawn's cone, cracked stone with fur bursting out
    cone = shag([(432, 556), (568, 556), (600, 650), (640, 770), (690, 898), (310, 898), (360, 770), (400, 650)], 30,
                lambda x, y: 14 if y < 760 else 2, (0, .5), 5)

    def cdeco():
        c.drawRect(skia.Rect.MakeLTRB(290, 540, 710, 910), lin((0, 540), (0, 900), [FUR[1], FUR[1], TAN[2]]))
        c.drawPath(smooth([(400, 600), (500, 580), (600, 600), (650, 780), (690, 910), (310, 910), (350, 780)], True, .6),
                   lin((0, 600), (0, 900), [alpha(TAN[1], .9), IVORY[1], IVORY[1]], [0, .55, 1]))
        stone_cracks(c, 360, 640, 700, 820, 4, 3)
        strokes(c, 320, 560, 680, 760, 30, 18, 4)
    solid(c, cone, FUR, LW, (-26, -8), True, cdeco)
    for sx in (-1, 1):                         # front legs with clawed paws
        x = 500 + sx * 70
        leg = shag([(x - 40, 700), (x + 40, 700), (x + 34, 880), (x - 34, 880)], 16, 8, (0, .3), 7 + sx)
        solid(c, leg, FUR, 13, (-10 * sx, -6), True)
        paw = smooth([(x - 54, 906), (x - 48, 872), (x, 860), (x + 48, 872), (x + 54, 906), (x, 916)], True, .8)
        solid(c, paw, FUR, 12, (-8, -8))
        for k in (-1, 0, 1): claw(c, x + k * 22, 906, 90 + k * 8, 26, 7, CLAW, 0, 6)
    rb = 1 + .5 * a
    solid(c, shag(ellipse_pts(500, 562, 204, 58), 34, lambda x, y: (6 + 26 * clamp((y - 566) / 40)) * rb, (0, .45), 7, .3), FUR_D, LW, (-16, -10))
    solid(c, shag(ellipse_pts(500, 552, 176, 44), 30, lambda x, y: (4 + 20 * clamp((y - 556) / 32)) * rb, (0, .5), 8, .3), FUR, 12, (-12, -8))
    c.save()
    c.translate(w * 3, w * 2 - 14 * a)
    c.rotate(w * 1.4 - 3 * a, 500, 560)
    head(c, t, a, 1)
    c.restore()


def profile_head(c, t, a, seed=2, jaw=None):
    """the werewolf's long head seen from the side, snout towards -x; origin at the eye. jaw = how far the mouth opens (degrees)"""
    lw = LW / 1.2
    H = (-30, 60)
    ja = -(16 + 30 * a) if jaw is None else -jaw
    c.save()
    c.rotate(22 * a + 9 * twitch(t, 2), 84, -112)
    ear = shag([(34, -100), (60, -170), (98, -238), (128, -160), (126, -100), (90, -86)], 14, 8, (0, 0), 21, .3)
    solid(c, ear, FUR, 11, (-8, -8), True, lambda: c.drawPath(smooth([(70, -110), (96, -200), (112, -120)], True), paint(0xFF6A4440)))
    c.restore()
    upl = [(-40, 58), (-90, 54), (-134, 46), (-176, 34)]
    lol = rot(upl, ja, *H)
    mouth_hole(c, [H] + upl + lol[::-1], 30, 150)
    for k, x in enumerate((-160, -128, -96)): fang(c, x, 48 - k * 4, 30 + 12 * a - k * 6, 2, 9)
    for k, q in enumerate(rot([(-150, 58), (-112, 62)], ja, *H)): fang(c, q[0], q[1], -(24 + 8 * a), 0, 8)
    c.save()
    c.rotate(ja, *H)
    solid(c, smooth([(-170, 38), (-120, 50), (-60, 58), (-10, 64), (-26, 82), (-82, 92), (-140, 84), (-166, 62)], True, .8), TAN, 10, (-6, -10))
    c.restore()
    hd = shag([(134, -6), (122, -78), (74, -124), (4, -140), (-68, -128), (-120, -96), (-160, -60), (-186, -26), (-200, 6), (-196, 28), (-176, 38),
               (-120, 50), (-60, 58), (0, 70), (66, 80), (124, 46)], 30, lambda x, y: 16 if x > -40 else 3, (.2, .2), 23)

    def hdeco():
        c.drawRect(skia.Rect.MakeLTRB(-210, -150, 150, 90), lin((0, -140), (0, 80), [FUR[0], FUR[1], FUR_D[1]]))
        c.drawPath(smooth([(-204, -14), (-160, -40), (-100, -26), (-64, 4), (-36, 44), (-6, 70), (-80, 66), (-150, 56), (-196, 38)], True, .8), paint(TAN[0]))
        c.drawPath(smooth([(-6, -84), (-36, -96), (-74, -86)], False), paint(alpha(FUR_D[2], .9), 14))
        for k in range(3): c.drawLine(30 + k * 14, -96, 14 + k * 14, -20, paint(0xFFB46A6A, 6))
        ns = smooth([(-206, -12), (-176, -20), (-162, 0), (-174, 22), (-200, 20)], True, .8)
        c.drawPath(ns, paint(0xFF241816))
        c.drawCircle(-190, -8, 5, paint(0x88FFFFFF))
        for k in range(3): c.drawPath(smooth([(-150 + k * 12, -30 + k * 6), (-136 + k * 12, -16 + k * 6)], False), paint(alpha(INKB, .5), 5))
    solid(c, hd, FUR, lw, (-18, -12), True, hdeco)
    weye(c, -40, -56, 34, (-.55, .15), a, -1, t, seed)


def prowler(c, t, a):
    """knight: a werewolf's long head and neck make the horse head (faces left); a shaggy crest is the mane"""
    w = math.sin(t * 2)
    base(c, 205, 800, (256, 888, 752))
    c.drawOval(skia.Rect.MakeLTRB(270, 862, 740, 900), paint(0x3A20102A))
    c.save()
    c.rotate(-10 * a + w * .5, 520, 900)
    mp, MS = tube(curve([(560, 196, 1), (640, 250, 1), (694, 350, 1), (728, 480, 1), (748, 620, 1), (756, 760, 1)], 6))
    L = MS[-1][7]
    locks = []
    for k in range(14):
        q = at(MS, 16 + k * (L - 40) / 13)
        sg = 1 if q[4] > 0 else -1
        dx, dy = q[4] * sg * .8 + q[2] * .55 + .25 * a, q[5] * sg * .8 + q[3] * .55
        n_ = math.hypot(dx, dy)
        ln = (80 - k * 2) * (1 + .3 * a) * (1 + .07 * math.sin(t * 5 + k))
        locks.append(tuft((q[0] - q[4] * sg * 18, q[1] - q[5] * sg * 18), (dx / n_, dy / n_), ln, 24, 8))
    for p in locks: c.drawPath(p, paint(INKB, 24))
    for p in locks:
        b = p.getBounds()
        c.drawPath(p, lin((b.left(), b.top()), (b.right(), b.bottom()), [FUR_D[0], FUR_D[1], FUR_D[2]]))
    neck = shag([(456, 420), (520, 330), (590, 230), (640, 290), (684, 400), (712, 530), (726, 680), (736, 830), (734, 900), (312, 900), (300, 850),
                 (314, 770), (350, 690), (400, 600), (436, 520)], 44, lambda x, y: 12 if y < 820 else 2, (0, .3), 9)

    def ndeco():
        c.drawRect(skia.Rect.MakeLTRB(280, 200, 760, 910), lin((0, 300), (0, 900), [FUR[0], FUR[1], FUR_D[1]]))
        c.drawPath(smooth([(300, 905), (280, 850), (296, 770), (336, 688), (392, 598), (432, 516), (460, 430), (520, 452), (498, 560), (456, 672),
                           (424, 780), (430, 905)], True), lin((330, 0), (500, 0), [TAN[0], TAN[1], alpha(TAN[1], 0)], [0, .6, 1]))
        c.drawPath(smooth([(300, 905), (300, 820), (420, 800), (560, 830), (734, 820), (734, 910)], True, .6), paint(IVORY[1]))
        stone_cracks(c, 340, 700, 760, 820, 9, 4)
        strokes(c, 310, 320, 740, 800, 44, 18, 6, 110)
    solid(c, neck, FUR, LW, (-30, -10), True, ndeco)
    for k, (x, y) in enumerate(((364 - 56 * a, 906 - 16 * a), (462, 912))):
        pw = smooth([(x - 58, y + 2), (x - 50, y - 26), (x, y - 38), (x + 52, y - 24), (x + 58, y + 4), (x, y + 12)], True, .8)
        solid(c, pw, FUR, 12, (-8, -8))
        for j in (-1, 0, 1): claw(c, x + j * 22 - 20, y + 2, 160 + j * 10, 26, 7, CLAW, 0, 6)
    c.save()
    c.translate(428 - 18 * a + w * 3, 296 + 10 * a + w * 2)
    c.rotate(-28 + 8 * a + w * 1.5)
    c.scale(1.2, 1.2)
    profile_head(c, t, a, 2)
    c.restore()
    c.restore()
    if a > .1:          # motion lines of the leap
        for k in range(4):
            y = 250 + k * 100 + (k % 2) * 24
            x0 = 790 + (k % 2) * 30
            ln = 150 * a * (1 - .12 * k)
            c.drawLine(x0, y, x0 + ln, y + 8, paint(alpha(INKB, a), 10))
            c.drawLine(x0 + 10, y, x0 + ln * .7, y + 6, paint(alpha(AMB_L, .8 * a), 3))


def howler(c, t, a):
    """bishop: a tall thin werewolf; its head thrown back to howl makes the bishop's pointed top, the ruff its collar"""
    w = math.sin(t * 1.8)
    base(c, 240, 760, (282, 888, 718))
    c.drawOval(skia.Rect.MakeLTRB(300, 870, 700, 906), paint(0x3A20102A))
    body = shag([(430, 560), (570, 560), (604, 660), (640, 780), (676, 898), (324, 898), (360, 780), (396, 660)], 30,
                lambda x, y: 12 if y < 780 else 2, (0, .5), 31)

    def bdeco():
        c.drawRect(skia.Rect.MakeLTRB(300, 540, 700, 910), lin((0, 560), (0, 900), [FUR[0], FUR[1], FUR_D[1]]))
        c.drawPath(smooth([(440, 600), (500, 586), (560, 600), (600, 760), (640, 910), (360, 910), (400, 760)], True, .6),
                   lin((0, 600), (0, 900), [alpha(TAN[1], .9), IVORY[1], IVORY[1]], [0, .5, 1]))
        stone_cracks(c, 380, 620, 720, 820, 13, 3)
        strokes(c, 330, 570, 670, 760, 30, 18, 14)
    solid(c, body, FUR, LW, (-26, -8), True, bdeco)
    # thin arms hanging down with claws
    for sx in (-1, 1):
        sh, el, hd_ = (500 + sx * 92, 610), (500 + sx * 150, 700 - 40 * a), (500 + sx * 160, 800 - 90 * a)
        limb(c, [sh, el, hd_], [30, 26, 22], FUR, 12)
        an = math.degrees(math.atan2(hd_[1] - el[1], hd_[0] - el[0]))
        for k in (-1, 0, 1): claw(c, hd_[0], hd_[1], an + k * 24, 30, 6, CLAW, .2 * sx, 6)
    # the collar ruff
    solid(c, shag(ellipse_pts(500, 562, 160, 44), 28, lambda x, y: 6 + 22 * clamp((y - 566) / 34), (0, .45), 33, .3), FUR_D, LW, (-14, -10))
    # head thrown back, snout to the sky: the howl (and the bishop's pointed top)
    hw = clamp(.3 + .7 * a)
    neck = shag([(436, 580), (564, 580), (560, 460), (530, 330), (470, 320), (440, 460)], 22, 12, (0, .3), 34)
    solid(c, neck, FUR, LW, (-20, -10), True, lambda: c.drawPath(smooth([(470, 580), (520, 580), (490, 380), (470, 330)], True), paint(alpha(TAN[1], .8))))
    c.save()
    c.translate(490 + w * 3, 350 - 16 * hw)
    c.rotate(64 + 6 * hw + w * 2)
    c.scale(1.02, 1.02)
    profile_head(c, t, .2 + .5 * hw, 3, jaw=10 + 46 * hw)
    c.restore()
    if a > .2:             # howl rings rising
        k = clamp((a - .2) / .8)
        for j in range(3):
            r = 70 + j * 50 + (t * 120 % 50)
            c.drawArc(skia.Rect.MakeXYWH(420 - r, 150 - r * .7, 2 * r, 1.4 * r), 215, 110, False, paint(alpha(AMB_L, .7 * k * (1 - j / 3)), 10))


def brute(c, t, a):
    """rook: a cracked white stone tower; a hulking werewolf bursts out of its top between the battlements, huge clawed arms out of the sides"""
    w = math.sin(t * 2)
    base(c, 205, 795, (258, 888, 742))
    c.drawOval(skia.Rect.MakeLTRB(270, 862, 730, 900), paint(0x3A20102A))
    tw = box(300, 420, 400, 480, 22)

    def twdeco():
        for r_, y in enumerate(range(440, 900, 52)):
            c.drawLine(300, y, 700, y, paint(0x556A5A40, 6))
            for x in range(330 + (r_ % 2) * 50, 700, 100): c.drawLine(x, y, x, y + 52, paint(0x446A5A40, 5))
        stone_cracks(c, 340, 660, 450, 800, 17, 6)
        c.drawPath(smooth([(420, 420), (460, 520), (500, 470), (540, 560), (580, 420)], True, .2), paint(FUR_D[2]))
    solid(c, tw, IVORY, LW, (-30, -8), True, twdeco)
    # the werewolf's shoulders and chest rising out of the tower
    sh = furry([(330, 430), (380, 350), (500, 320), (620, 350), (670, 430), (600, 460), (500, 470), (400, 460)], 30, 16, 51)
    solid(c, sh, FUR, LW, (-20, -10), True, lambda: c.drawOval(skia.Rect.MakeLTRB(410, 360, 590, 470), lin((0, 360), (0, 470), [TAN[0], TAN[2]])))
    # battlements of the broken rim in front of the fur
    for k, x in enumerate((282, 412, 542, 672)):
        if k in (1, 2): continue
        solid(c, box(x - 6, 380 - (8 if k % 3 else 0), 56, 70, 10), IVORY, 12, (-8, -6))
    rim = box(272, 430, 456, 64, 18)
    solid(c, rim, IVORY, LW, (-20, -8), True, lambda: cracks(c, [(600, 436), (588, 460), (604, 486)]))
    # arms bursting from the sides
    for sx in (-1, 1):
        s0 = (500 + sx * 160, 400)
        el = (500 + sx * lerp(300, 330, a), lerp(520, 330, a))
        hd_ = (500 + sx * lerp(300, 360, a), lerp(690, 200, a))
        limb(c, [s0, el, hd_], [64, 54, 46], FUR, 13)
        an = math.degrees(math.atan2(hd_[1] - el[1], hd_[0] - el[0]))
        wpaw(c, hd_[0], hd_[1], 52, an, 54 + 20 * a)
    c.save()
    c.translate(w * 3, w * 2 - 10 * a)
    c.translate(500, 420)
    c.scale(.78, .78)
    c.translate(-500, -560)
    head(c, t, .3 + .7 * a, 5)
    c.restore()


NO_CROWN = False      # thumbnails only: hide the alpha's crown
EYE_K = 1.            # thumbnails only: bigger eyes
EYE_GLOW = 0.         # thumbnails only: extra glow round the eyes
NO_SKIRT = False      # thumbnails only: hide the torn stone skirt
SNOUT = 0.            # thumbnails only: extra muzzle length (a long wolf snout)
DROOL = False         # thumbnails only: saliva strands from the fangs
DARK_BELLY = False    # thumbnails only: darker chest, no plush-toy tan belly
SLIM = 1.             # thumbnails only: torso width
FANG_K = 1.           # branding only: longer upper fangs
ALPHA_POSE = {}       # thumbnails only: override L_el / L_pw / L_ang (left arm)


def alpha_(c, t, a):
    """queen: the Alpha, a huge werewolf rising on its hind legs, clawed hands up; a gold crown makes the queen's coronet"""
    w = math.sin(t * 2)
    br = math.sin(t * 2.4)
    base(c, 175, 825, (236, 888, 764))
    c.drawOval(skia.Rect.MakeLTRB(250, 864, 750, 904), paint(0x3A20102A))
    for sx in (-1, 1):
        x = 500 + sx * 108
        ft = smooth([(x - 76, 908), (x - 66, 870), (x, 852), (x + 66, 870), (x + 76, 908), (x, 918)], True, .8)
        solid(c, ft, FUR, 12, (-10, -8))
        for k in range(4): claw(c, x - 42 + k * 28, 908, 90, 28, 7, CLAW, .1 * sx, 6)
    sc = 1 + .012 * br
    tor = shag([(500, 380), (612, 396), (680, 470), (698, 580), (712, 700), (720, 810), (684, 896), (316, 896), (280, 810), (288, 700), (302, 580),
                (320, 470), (388, 396)], 44, lambda x, y: 18 if y < 840 else 4, (0, .4), 61)

    def tdeco():
        c.drawRect(skia.Rect.MakeLTRB(260, 380, 740, 900), lin((0, 400), (0, 900), [FUR[0], FUR[1], FUR_D[1]]))
        belly = shag([(500, 520), (596, 548), (632, 680), (626, 800), (586, 884), (414, 884), (374, 800), (368, 680), (404, 548)], 26, 12, (0, .4), 62)
        bc = [0xFF8A7462, 0xFF5E4A3A, 0xFF3B2A1E] if DARK_BELLY else [TAN[0], TAN[1], TAN[2]]
        c.drawPath(belly, lin((0, 520), (0, 880), bc))
        for k in range(3): c.drawPath(smooth([(430, 600 + k * 70), (500, 620 + k * 70), (570, 600 + k * 70)], False), paint(alpha(bc[2], .7), 6))
        strokes(c, 300, 400, 700, 880, 50, 20, 63)
    c.save()
    c.translate(500, 896)
    c.scale(SLIM, sc)
    c.translate(-500, -896)
    solid(c, tor, FUR, LW, (-30, -10), True, tdeco)
    c.restore()
    # a torn white stone skirt still round her hips: she was a queen piece
    if not NO_SKIRT:
        skirt = smooth([(296, 760), (360, 730), (430, 760), (500, 728), (570, 760), (640, 730), (704, 760), (716, 900), (284, 900)], True, .3)
        solid(c, skirt, IVORY, LW, (-24, -8), True, lambda: stone_cracks(c, 320, 680, 770, 830, 65, 4))
    L_sh, R_sh = (392, 476), (608, 476)
    L_el = ALPHA_POSE.get('L_el', (lerp(296, 262, a), lerp(446, 520, a)))
    L_pw = ALPHA_POSE.get('L_pw', (lerp(272, 238, a), lerp(282, 400, a)))
    R_el = ALPHA_POSE.get('R_el', (lerp(704, 764, a), lerp(446, 380, a)))
    R_pw = ALPHA_POSE.get('R_pw', (lerp(728, 800, a), lerp(282, 200, a)))
    limb(c, [L_sh, L_el, L_pw], [60, 50, 42], FUR, 12)
    limb(c, [R_sh, R_el, R_pw], [60, 50, 42], FUR, 12)
    wpaw(c, L_pw[0], L_pw[1], 56, ALPHA_POSE.get('L_ang', lerp(-104, -150, a)), 74)
    wpaw(c, R_pw[0], R_pw[1], 56 * (1 + .1 * a), ALPHA_POSE.get('R_ang', lerp(-76, -120, a)), lerp(74, 96, a), 1 + .4 * a)
    # mane round the neck
    solid(c, shag(ellipse_pts(500, 440, 190, 60), 34, lambda x, y: 8 + 26 * clamp((y - 440) / 40), (0, .45), 64, .35), FUR_D, LW, (-14, -10))
    c.save()
    c.translate(w * 3, w * 2 - 12 * a)
    c.rotate(w * 1.2 - 4 * a, 500, 470)
    c.translate(500, 440)
    c.scale(.84, .84)
    c.translate(-500, -560)
    head(c, t, .25 + .75 * a, 7)
    # the gold crown between the ears
    if NO_CROWN:
        c.restore()
        return
    c.save()
    c.rotate(-6 + w * 2 + 6 * a, 500, 180)
    solid(c, smooth([(410, 186), (414, 140), (424, 100), (442, 136), (460, 84), (478, 130), (500, 64), (522, 130), (540, 84), (558, 136),
                     (576, 100), (586, 140), (590, 186)], True, .15), GOLD, 11, (-8, -6), True,
          lambda: c.drawLine(410, 168, 590, 168, paint(0x55A8720E, 8)))
    for k, (x, y) in enumerate(((424, 100), (460, 84), (500, 64), (540, 84), (576, 100))):
        r = (11, 12, 15, 12, 11)[k]
        halo(c, x, y - 4, r * 2.8, .5 + .3 * math.sin(t * 4 + k))
        q = skia.Path()
        q.addCircle(x, y - 4, r)
        solid(c, q, [0xFFFFD0E0, 0xFFE83A6A, 0xFF8A1030], 8, (-4, -4))
    c.restore()
    c.restore()


def silver(c, t, a):
    """Stockfish's silver pawn: a polished metal pawn with a stern little face"""
    base(c, 245, 755, (282, 888, 718), SILV)
    cone = smooth([(440, 560), (560, 560), (590, 660), (630, 790), (676, 898), (324, 898), (370, 790), (410, 660)], True, .6)

    def sh():
        for k in range(3):
            x = 420 + k * 26
            c.drawLine(x, 600, x - 40, 890, paint(0x88FFFFFF, 10 - k * 3))
    solid(c, cone, SILV, LW, (-30, -8), True, sh)
    solid(c, box(330, 520, 340, 64, 30), SILV, LW, (-20, -8))
    hd = oval(500, 380, 150, 150)
    solid(c, hd, SILV, LW, (-30, -12), True, lambda: c.drawOval(skia.Rect.MakeXYWH(400, 270, 80, 60), paint(0xCCFFFFFF)))
    for sx in (-1, 1):
        x = 500 + sx * 52
        c.drawCircle(x, 392, 20, paint(INKB))
        c.drawCircle(x - 6, 386, 6, paint(0xFFFFFFFF))
        c.drawLine(x - 30 * sx, 350, x + 22 * sx, 362, paint(INKB, 12))
    c.drawLine(470, 452, 530, 452, paint(INKB, 9))
    ph = (t * .7) % 2.4                       # a sparkle running over the metal
    if ph < .6:
        k = math.sin(ph / .6 * math.pi)
        x, y = 560, 300
        for an in (0, 90):
            c.save()
            c.translate(x, y)
            c.rotate(an + 45)
            c.drawOval(skia.Rect.MakeXYWH(-46 * k, -7 * k, 92 * k, 14 * k), paint(0xFFFFFFFF))
            c.restore()


# ---------------------------------------------------------------- public interface
KINDS = ('pup', 'prowler', 'howler', 'brute', 'alpha', 'silver')
FUNCS = dict(pup=pup, prowler=prowler, howler=howler, brute=brute, alpha=alpha_, silver=silver)
TOPS = dict(pup=18, prowler=-32, howler=-8, brute=4, alpha=-24, silver=215)
draw, sprite, EYES = P.monster_api(FUNCS, TOPS)

# the thumbnail: the alpha, recoloured snow-white (dark fur would merge with the black queen), long snout, no crown
THUMB = dict(kind='alpha', h=820, act=1., flip=True, mouth=(-.05, -.66), whiten=.85, accent=0xFFFF5A3A)


def thumb_setup():
    global NO_CROWN, SNOUT, DARK_BELLY, EYE_K, EYE_GLOW
    NO_CROWN, SNOUT, DARK_BELLY, EYE_K, EYE_GLOW = True, 1., True, 1.2, .5


if __name__ == '__main__':
    import os
    os.makedirs('tmp', exist_ok=True)
    P.test_sheet(draw, KINDS, 'tmp/monsters.png')
    print('drawn tmp/monsters.png')
