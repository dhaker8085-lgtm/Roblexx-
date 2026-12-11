"""monsters.py - THE ART OF THIS VIDEO (example theme: monsters from the dark side of the Moon).
Rewrite this file for every new theme. The engine only uses the interface below; everything else is free.

INTERFACE (used by engine.py, render.py, make_thumbs.py, check.py)
  KINDS = ('pup', 'prowler', 'howler', 'brute', 'alpha', 'silver')   fixed internal names:
          pup = pawn monster, prowler = knight monster, howler = bishop monster, brute = rook monster,
          alpha = queen monster (the boss), silver = Stockfish's pawns in the final battle (the weakness, e.g. sun pawns)
  draw(c, kind, x, yb, h, t, act=0., flip=False)  draw one monster, base centre at (x, yb), h pixels tall, time t (s),
          act 0..1 = action pose (jaws open, leap, power), flip = mirror
  sprite(kind, t, act=0., px=300) -> skia.Image   cached small picture (same layout as draw: 1.5*px wide, 1.12*px tall,
          base centre at (0.75*px, 1.1*px)); artkit.monster_api() builds both draw and sprite for you
  TOPS  {kind: highest y drawn at rest in the 1000x1100 box}   (scales the box so h = real height)
  EYES  {kind: [(x, y, r), ...]} eye positions at rest (artkit.record_eyes; may be {} -> no glowing eyes in silhouettes)
  weye(c, x, y, r, look, a, tilt, t, seed)       one glowing monster eye (outro "eyes in the dark", optional)
  THUMB dict (optional) for make_thumbs.py:
          kind  = which monster bites the queen on the thumbnail (should be LIGHT/WHITE in colour)
          h     = its height in the 1920x1080 thumbnail canvas, act = pose, flip = face left
          mouth = (dx, dy) of its mouth relative to (x, yb) as fractions of h (where the bitten chunk is held)
          whiten = 0..1 automatic snow-white recolour for dark monsters (0 = keep colours)
          accent = 0xAARRGGBB glow colour behind it
  thumb_setup() (optional) sets thumbnail-only switches before the thumbnail is drawn
  python monsters.py  -> tmp/monsters.png (look at it!)

THIS THEME
  pup     = CRATER CRAWLER  (pawn)   round moon-rock creature, 6 spindly legs, glowing cyan eyes
  prowler = MOON WORM       (knight) pale segmented worm, lamprey mouth, knight S-curve silhouette
  howler  = SHADOW WALKER   (bishop) dark shadow wraith, pointed hood, wispy edges, long clawed arms
  brute   = ROCK GOLEM      (rook)   stacked moon-rock tower, cyan glowing cracks, huge stone fists
  alpha   = THE ECLIPSE     (queen)  black round head, gold corona ring, cyan slit eyes, wide jagged mouth
  silver  = SUN PAWN        (Stockfish) warm glowing gold pawn with a worried face
"""
import math, random
import skia
from fx import *
import artkit as P
from artkit import (INKB, IVORY, LW, GOLD, CLAW, CRACK, smooth, lin, rad, halo, box, solid, limb, cracks, base,
                       blink_at, twitch, rot, moved, oval, ellipse_pts, curve, tube, at, edge, shag, strokes, claw,
                       fang, tuft, mouth_hole, claw_marks)
from artkit import eye as _p_eye


def eye(c, x, y, r, look=(0, 0), lid=0., tilt=1, glow=1., blink=0., style=None, brow=None):
    """artkit.eye, but every moon eye is cyan with a cyan glow (Stockfish's 'red' eye stays red)"""
    if style is None: style = 'moon'
    old = P.AMB
    if style != 'red': P.AMB = 0xFF7FF4FF
    try: _p_eye(c, x, y, r, look, lid, tilt, glow, blink, style, brow)
    finally: P.AMB = old

# glow colours of this theme (eyes); claw_marks keeps artkit's amber unless artkit.AMB is changed
AMB   = 0xFF7FF4FF   # cyan core glow
AMB_L = 0xFFCCFAFF   # pale cyan
AMB_D = 0xFF2A8898   # deep teal

# ---- palette -------------------------------------------------------
MOON   = [0xFFC9CED8, 0xFF8A90A0, 0xFF3E4352]   # moon rock: light, mid, dark
MOON_D = [0xFFACB2C0, 0xFF686E80, 0xFF2A2E3C]   # darker rock
WORM   = [0xFFE8ECF4, 0xFFBCC0CC, 0xFF7E8494]   # pale segmented worm flesh
VDARK  = [0xFF2A2438, 0xFF181424, 0xFF0A0810]   # deep shadow/void
SHADOW_MID = 0xFF3A3050                          # violet-dark for arms

P.IRIS['moon'] = [0xFFE0FCFF, 0xFF7FF4FF, 0xFF18A8CC, 0xFF0A4A5C]   # cyan iris

# thumbnail-only switches (the video art never changes them)
NO_CROWN   = False
EYE_K      = 1.
EYE_GLOW   = 0.
NO_SKIRT   = False
SNOUT      = 0.        # no-op here (kept for API compat)
DROOL      = False     # no-op
DARK_BELLY = False     # no-op
SLIM       = 1.
FANG_K     = 1.
ALPHA_POSE = {}
HEAD_K     = 1.        # thumbnails: bigger Eclipse head


def weye(c, x, y, r, look, a, tilt, t, seed):
    """glowing cyan moon eye (render.py calls monsters.weye for eyes glowing in the dark)"""
    eye(c, x, y, r * EYE_K, look, .55 + .3 * a, tilt, 1.3 + .6 * a, blink_at(t, seed), 'moon', [MOON[1], MOON[2]])


def moon_crack(c, x0, x1, y0, y1, seed=1, n=4):
    """glowing cyan crack lines on a surface"""
    rr = random.Random(seed)
    for _ in range(n):
        x, y = rr.uniform(x0, x1), rr.uniform(y0, y1)
        pts = [(x, y)]
        for k in range(3):
            x += rr.uniform(-30, 30)
            y += rr.uniform(14, 34)
            pts.append((x, y))
        c.drawPath(smooth(pts, False, 0.), paint(MOON[2], 9))
        c.drawPath(smooth(pts, False, 0.), paint(AMB, 3))


# ---------------------------------------------------------------- pup = CRATER CRAWLER
def pup(c, t, a):
    """pawn: moon-rock creature – stone cone body with craters, round head on top, 6 spindly legs; act = crouch+spring"""
    w = math.sin(t * 2.2)
    base(c, 225, 775, (262, 888, 738), MOON)
    c.drawOval(skia.Rect.MakeLTRB(282, 870, 718, 906), paint(0x3A20102A))
    # stone cone body (the pawn piece shape) – extends up to y=490 so the head ball nests in top
    cone = shag([(432, 490), (568, 490), (600, 600), (640, 730), (690, 898),
                 (310, 898), (360, 730), (400, 600)], 30,
                lambda x, y: 14 if y < 760 else 2, (0, .5), 5)
    def cdeco():
        c.drawRect(skia.Rect.MakeLTRB(290, 474, 710, 910),
                   lin((0, 474), (0, 900), [MOON[0], MOON[1], MOON[2]]))
        moon_crack(c, 360, 640, 650, 790, 4, 3)
        strokes(c, 320, 500, 680, 720, 28, 16, 4)
        # craters on the cone body
        for cx_, cy_, cr_ in ((440, 600, 20), (560, 630, 16), (490, 695, 18), (606, 718, 13), (422, 745, 12)):
            c.drawCircle(cx_, cy_, cr_, paint(MOON[2]))
            c.drawCircle(cx_ + cr_ * .3, cy_ - cr_ * .28, cr_ * .38, paint(0x55FFFFFF))
    solid(c, cone, MOON, LW, (-26, -8), True, cdeco)
    # 6 spindly bent legs from the cone sides (3 per side), lowest legs touch base ring
    for sx in (-1, 1):
        for k in range(3):
            bx = 500 + sx * (162 + k * 8)
            by_b = 610 + k * 72
            kx = 500 + sx * (232 + k * 18)
            ky = by_b + 50 + k * 10
            fx = 500 + sx * (290 + k * 22)
            fy = by_b + 110 + k * 18
            limb(c, [(bx, by_b), (kx, ky), (fx, fy)], [10, 7, 5], MOON_D, 7., False)
            claw(c, fx, fy, 90 + sx * 15, 15, 4, CLAW, 0, 4)
    # round moon-rock HEAD ball – at calm pose sits low, nested in the cone top
    hy_h = 528 - 82 * a   # rises on jump; at a=0 center is INSIDE the cone top
    rx_, ry_ = 148, 144 + 20 * a * (1 - a)
    head_ball = oval(500, hy_h, rx_, ry_)
    def hdeco():
        strokes(c, 500 - rx_, hy_h - ry_, 500 + rx_, hy_h + ry_, 24, 12, 71)
        moon_crack(c, 420, 580, hy_h - 50, hy_h + 60, 7, 3)
        for cx_, cy_, cr_ in ((456, hy_h - 48, 20), (548, hy_h - 14, 15), (482, hy_h + 48, 13)):
            c.drawCircle(cx_, cy_, cr_, paint(MOON[2]))
            c.drawCircle(cx_ + cr_ * .3, cy_ - cr_ * .3, cr_ * .38, paint(0x55FFFFFF))
    solid(c, head_ball, MOON, LW, (-22, -10), True, hdeco)
    # big glowing cyan eyes on the head
    r = 34 * EYE_K
    if EYE_GLOW:
        for ex in (450, 550):
            halo(c, ex, hy_h - 24, r * 3., EYE_GLOW, AMB)
    weye(c, 450, hy_h - 24, r, (.2,  .18), a,  1, t, 11)
    weye(c, 550, hy_h - 24, r, (-.2, .18), a, -1, t, 12)
    # small mouth with tiny fangs
    d = 24 + 44 * a
    if d > 4:
        mouth_hole(c, [(462, hy_h + 60), (500, hy_h + 68), (538, hy_h + 60),
                       (548, hy_h + 76 + d * .4), (520, hy_h + 92 + d),
                       (500, hy_h + 96 + d), (480, hy_h + 92 + d),
                       (452, hy_h + 76 + d * .4)], hy_h + 60, hy_h + 96 + d)
        for sx_ in (-1, 1):
            fang(c, 500 + sx_ * 24, hy_h + 68, -(10 + 5 * a), sx_ * 2, 7)


# ---------------------------------------------------------------- prowler = MOON WORM
def prowler(c, t, a):
    """knight: pale segmented worm bursting from cracked stone knight; act = lamprey mouth gapes wide"""
    w = math.sin(t * 1.9)
    base(c, 205, 800, (256, 888, 752), MOON)
    c.drawOval(skia.Rect.MakeLTRB(270, 862, 740, 900), paint(0x3A20102A))
    c.save()
    c.rotate(-8 * a + w * .4, 520, 900)
    # small stone collar at the BASE only (y=810-910) – worm bursts out above
    neck_pts = [(424, 820), (500, 802), (576, 820), (610, 866), (650, 912),
                (350, 912), (390, 866)]
    neck = shag(neck_pts, 20, lambda x, y: 8 if y < 860 else 2, (0, .4), 9)
    def ndeco():
        c.drawRect(skia.Rect.MakeLTRB(338, 800, 662, 918),
                   lin((0, 800), (0, 912), [MOON[0], MOON[1], MOON[2]]))
        moon_crack(c, 380, 620, 826, 876, 9, 3)
    solid(c, neck, MOON, LW, (-22, -8), True, ndeco)
    # worm body: WIDE tube that curves from base up and left (knight silhouette)
    spine = curve([(516, 876, 96), (524, 764, 88), (516, 652, 80),
                   (496, 542, 70), (460, 432, 60), (408, 330, 50),
                   (352, 236, 40), (308, 158, 30), (276, 108, 22)], 10)
    wp, WS = tube(spine)
    # draw worm body with gradient and segment rings
    def wdeco():
        b = wp.getBounds()
        c.drawRect(skia.Rect.MakeLTRB(b.left(), b.top(), b.right(), b.bottom()),
                   lin((b.left(), 0), (b.right(), 0), [WORM[0], WORM[1], WORM[2]]))
        strokes(c, b.left(), b.top(), b.right(), b.bottom(), 22, 12, 23, 110, 0x48FFFFFF, 0x28000000)
    solid(c, wp, WORM, 14, (-14, -8), True, wdeco)
    # segment ring grooves (more prominent)
    Lw = WS[-1][7]
    s_ = 28.
    while s_ < Lw - 14:
        q = at(WS, s_)
        c.drawOval(skia.Rect.MakeLTRB(q[0] - q[6] * .90, q[1] - q[6] * .20,
                                      q[0] + q[6] * .90, q[1] + q[6] * .20),
                   paint(alpha(INKB, .50), 5))
        s_ += max(16., q[6] * 1.2)
    # lamprey mouth (large disc, facing left)
    hx, hy = 276, 106
    mr = 60 + 30 * a   # much larger head
    # dark inner cavity
    c.drawCircle(hx, hy, mr, paint(INKB))
    c.drawCircle(hx, hy, mr - 2, rad(hx, hy, mr, [0xFF1A0806, 0xFF3A1810, 0xFF6A2820], [0, .5, 1]))
    # two rings of teeth
    for ring in range(2):
        tr = mr * (.87 - ring * .28)
        nt = 12 - ring * 2
        for k in range(nt):
            ang = k / nt * math.tau
            tx_, ty_ = hx + tr * math.cos(ang), hy + tr * math.sin(ang)
            ang_in = math.atan2(hy - ty_, hx - tx_)
            tooth_len = 10 + 5 * a + ring * 3
            x1_, y1_ = tx_ + math.cos(ang_in) * tooth_len, ty_ + math.sin(ang_in) * tooth_len
            c.drawPath(smooth([(tx_ + math.cos(ang_in - .3) * 5, ty_ + math.sin(ang_in - .3) * 5),
                               (x1_, y1_),
                               (tx_ + math.cos(ang_in + .3) * 5, ty_ + math.sin(ang_in + .3) * 5)], True, .4),
                       paint(0xFFEEEEEE))
            c.drawLine(tx_, ty_, x1_, y1_, paint(INKB, 3))
    # outer head disc
    head_p = oval(hx, hy, mr + 12, mr + 12)
    solid(c, head_p, WORM, 14, (-12, -8))
    # two glowing cyan eyes just above the head disc
    r = 22 * EYE_K
    if EYE_GLOW:
        halo(c, hx, hy - mr - 16, r * 2.8, EYE_GLOW, AMB)
    weye(c, hx - 24, hy - mr - 16, r, (.1,  .3), a,  1, t, 21)
    weye(c, hx + 24, hy - mr - 16, r, (-.1, .3), a, -1, t, 22)
    c.restore()
    if a > .1:   # motion lines (sprinting)
        for k in range(4):
            y_ = 260 + k * 90 + (k % 2) * 20
            x0_ = 790 + (k % 2) * 30
            ln_ = 140 * a * (1 - .12 * k)
            c.drawLine(x0_, y_, x0_ + ln_, y_ + 7, paint(alpha(INKB, a), 10))
            c.drawLine(x0_ + 10, y_, x0_ + ln_ * .7, y_ + 5, paint(alpha(AMB_L, .8 * a), 3))


# ---------------------------------------------------------------- howler = SHADOW WALKER
def howler(c, t, a):
    """bishop: tall dark shadow wraith rising from stone bishop base; act = arms spread, smoky tendrils"""
    w = math.sin(t * 1.7)
    base(c, 240, 760, (282, 888, 718), MOON)
    c.drawOval(skia.Rect.MakeLTRB(300, 870, 700, 906), paint(0x3A20102A))
    # stone bishop lower body with cracks
    body_stone = shag([(390, 580), (610, 580), (640, 680), (660, 800), (678, 900),
                       (322, 900), (340, 800), (360, 680)], 32,
                      lambda x, y: 12 if y < 800 else 2, (0, .5), 31)
    def bsdeco():
        c.drawRect(skia.Rect.MakeLTRB(310, 560, 690, 912),
                   lin((0, 560), (0, 900), [MOON[0], MOON[1], MOON[2]]))
        moon_crack(c, 350, 650, 720, 850, 13, 3)
    solid(c, body_stone, MOON, LW, (-20, -8), True, bsdeco)
    # shadow robe body (dark wispy shape)
    robe = shag([(396, 586), (604, 586), (620, 660), (636, 780), (650, 892),
                 (350, 892), (364, 780), (380, 660)], 36,
                lambda x, y: 16 if y < 800 else 3, (0, .45), 61)
    def rdeco():
        c.drawRect(skia.Rect.MakeLTRB(330, 570, 670, 900),
                   lin((0, 570), (0, 900), [VDARK[0], VDARK[1], VDARK[2]]))
        c.drawRect(skia.Rect.MakeLTRB(330, 570, 670, 900),
                   lin((330, 0), (670, 0), [0x00000000, 0x28483060, 0x00000000]))
    solid(c, robe, VDARK, LW, (-18, -8), True, rdeco)
    # hood: tall pointed shadow, bishop-mitre shape
    hood = shag([(386, 592), (500, 48), (614, 592)], 28,
                lambda x, y: 20 if y < 380 else 7, (.01, .18), 41, .2)
    def hdeco():
        c.drawRect(skia.Rect.MakeLTRB(360, 48, 640, 600),
                   lin((0, 48), (0, 600), [VDARK[0], VDARK[1]]))
        # subtle violet gleam up the hood
        c.drawPath(smooth([(488, 580), (492, 300), (500, 60), (508, 300), (512, 580)], True, .6),
                   lin((0, 60), (0, 580), [0x00000000, 0x30483060, 0x00000000]))
    solid(c, hood, VDARK, LW, (-12, -10), True, hdeco)
    # long thin dark arms
    for sx in (-1, 1):
        sh  = (500 + sx * 102, 636)
        el  = (500 + sx * lerp(196, 266, a), 702 - 42 * a)
        hd_ = (500 + sx * lerp(206, 328, a), lerp(822, 646, a))
        limb(c, [sh, el, hd_], [24, 17, 12], VDARK, 10., False)
        # claws at hand
        for k in (-1, 0, 1):
            claw(c, hd_[0] + k * 10 * sx, hd_[1], 90 + sx * 12 + k * 24,
                 22, 5, [0xFFCCFAFF, 0xFF7FF4FF, 0xFF1A6688], .2 * sx, 5)
        # smoky tendrils on act
        if a > .18:
            rr2 = random.Random(sx * 7 + 99)
            for j in range(3):
                tx_ = hd_[0] + sx * (38 + j * 32) * a
                ty_ = hd_[1] - (18 + j * 38) * a
                c.drawPath(smooth([(hd_[0], hd_[1]),
                                   (lerp(hd_[0], tx_, .5), lerp(hd_[1], ty_, .5) + 18),
                                   (tx_, ty_)], False),
                           paint(alpha(0xFF4A3268, .55 * a), 7))
    # two glowing cyan eyes deep in the hood shadow
    r = 33 * EYE_K
    if EYE_GLOW:
        for ex in (442, 558):
            halo(c, ex, 388, r * 3.2, EYE_GLOW, AMB)
    weye(c, 442, 388, r, (.22,  .18), a,  1, t, 31)
    weye(c, 558, 388, r, (-.22, .18), a, -1, t, 32)


# ---------------------------------------------------------------- brute = ROCK GOLEM
def brute(c, t, a):
    """rook: stacked moon-rock tower with glowing cyan cracks; act = fists raised, cracks flare"""
    w = math.sin(t * 2)
    base(c, 205, 795, (258, 888, 742), MOON)
    c.drawOval(skia.Rect.MakeLTRB(270, 862, 730, 900), paint(0x3A20102A))
    # tower body
    tw = box(292, 388, 416, 492, 24)
    def twdeco():
        # rock seam lines
        for i, y_ in enumerate(range(408, 876, 54)):
            c.drawLine(292, y_, 708, y_, paint(alpha(INKB, .5), 5))
            for x_ in range(330 + (i % 2) * 50, 710, 100):
                c.drawLine(x_, y_, x_, y_ + 54, paint(alpha(INKB, .4), 4))
        strokes(c, 312, 408, 688, 872, 38, 15, 51, 80, 0x30FFFFFF, 0x28000000)
        # glowing cyan cracks (brighter with act)
        cr_a = .4 + .6 * a
        rr3 = random.Random(17)
        for _ in range(7):
            x_ = rr3.uniform(330, 670)
            y_ = rr3.uniform(440, 850)
            pts_ = [(x_, y_)]
            for __ in range(3):
                x_ += rr3.uniform(-28, 28)
                y_ += rr3.uniform(12, 30)
                pts_.append((x_, y_))
            c.drawPath(smooth(pts_, False, 0.), paint(MOON[2], 9))
            c.drawPath(smooth(pts_, False, 0.), paint(alpha(AMB, cr_a), 4))
            if cr_a > .7:
                c.drawPath(smooth(pts_, False, 0.), paint(alpha(AMB_L, (cr_a - .7) * 2), 2))
    solid(c, tw, MOON, LW, (-28, -8), True, twdeco)
    # crenellations at top
    for k, x_ in enumerate((292, 414, 538, 660)):
        if k in (1, 2): continue
        solid(c, box(x_, 358, 88, 52, 11), MOON, 12, (-8, -6))
    # angry face panel
    face = box(360, 448, 280, 196, 18)
    def fdeco():
        c.drawRect(skia.Rect.MakeLTRB(364, 452, 636, 640),
                   lin((0, 452), (0, 640), [MOON_D[0], MOON_D[1]]))
        # furrowed angry brow ridges
        for sx_ in (-1, 1):
            c.drawPath(smooth([(500 + sx_ * 10, 486), (500 + sx_ * 70, 456),
                               (500 + sx_ * 112, 460), (500 + sx_ * 80, 480),
                               (500 + sx_ * 40, 488)], True, .6),
                       paint(MOON[2]))
        # rectangular angry mouth gash
        mh = 22 + 18 * a
        c.drawRect(skia.Rect.MakeLTRB(392, 582, 608, 582 + mh), paint(INKB))
        c.drawRect(skia.Rect.MakeLTRB(396, 586, 604, 578 + mh),
                   lin((0, 586), (0, 578 + mh), [0xFF1A0806, 0xFF3C1812]))
        for tx_ in range(402, 600, 32):
            fang(c, tx_, 584, 9 + 4 * a, 0, 5)
        for tx_ in range(402, 600, 32):
            fang(c, tx_, 578 + mh, -(7 + 3 * a), 0, 4)
    solid(c, face, MOON_D, 11, (-16, -8), True, fdeco)
    # golem eyes
    r = 30 * EYE_K
    if EYE_GLOW:
        for ex in (432, 568):
            halo(c, ex, 494, r * 3.5, .3 + .4 * a, AMB)
    weye(c, 432, 494, r, (.18,  .14), a,  1, t, 51)
    weye(c, 568, 494, r, (-.18, .14), a, -1, t, 52)
    # arms: huge rock fists – tucked in so they don't overhang the cell
    for sx in (-1, 1):
        s0  = (500 + sx * 148, 452)
        el  = (500 + sx * lerp(248, 236, a), lerp(518, 430, a))
        hd_ = (500 + sx * lerp(246, 222, a), lerp(642, 318, a))
        limb(c, [s0, el, hd_], [70, 58, 50], MOON, 13)
        # stone fist
        fist = oval(hd_[0], hd_[1], 56, 48)
        def fistdeco(h=hd_):
            strokes(c, h[0] - 56, h[1] - 48, h[0] + 56, h[1] + 48, 10, 10, 71)
            moon_crack(c, h[0] - 34, h[0] + 34, h[1] - 26, h[1] + 26, 83 + int(h[0]), 2)
        solid(c, fist, MOON, LW, (-16, -10), True, fistdeco)
        for k in range(3):
            claw(c, hd_[0] + sx * 30, hd_[1] - 18 + k * 14,
                 sx * (68 + k * 18) + 10, 20, 6, CLAW, 0, 6)


# ---------------------------------------------------------------- alpha = THE ECLIPSE
def alpha_(c, t, a):
    """queen: The Eclipse – black glossy head with gold corona, cyan slit eyes, wide jagged mouth, dark flowing robe"""
    w  = math.sin(t * 2)
    br = math.sin(t * 2.6)
    base(c, 175, 825, (236, 888, 764), MOON)
    c.drawOval(skia.Rect.MakeLTRB(250, 864, 750, 904), paint(0x3A20102A))
    # clawed feet
    for sx in (-1, 1):
        x_ = 500 + sx * 108
        ft = smooth([(x_ - 76, 908), (x_ - 66, 870), (x_, 852),
                     (x_ + 66, 870), (x_ + 76, 908), (x_, 918)], True, .8)
        solid(c, ft, MOON, 12, (-10, -8))
        for k in range(4):
            claw(c, x_ - 42 + k * 28, 908, 90, 24, 6, [AMB_L, AMB, AMB_D], .1 * sx, 5)
    # dark flowing robe body
    sc = 1 + .012 * br
    robe_pts = [(500, 406), (618, 426), (698, 506), (718, 656), (726, 814),
                (698, 904), (302, 904), (274, 814), (282, 656), (302, 506), (382, 426)]
    tor = shag(robe_pts, 44, lambda x, y: 18 if y < 850 else 4, (0, .4), 61)
    def tdeco():
        c.drawRect(skia.Rect.MakeLTRB(252, 410, 748, 908),
                   lin((0, 426), (0, 908), [VDARK[0], VDARK[1], VDARK[2]]))
        c.drawPath(smooth([(300, 426), (282, 610), (292, 790), (312, 904), (410, 904)], False),
                   paint(alpha(0x483060, .35), 32))
        moon_crack(c, 316, 684, 762, 844, 65, 3)
    c.save()
    c.translate(500, 896)
    c.scale(SLIM, sc)
    c.translate(-500, -896)
    solid(c, tor, VDARK, LW, (-28, -10), True, tdeco)
    c.restore()
    # torn stone skirt (queen piece shards)
    if not NO_SKIRT:
        skirt = smooth([(296, 762), (360, 732), (430, 762), (500, 730),
                        (570, 762), (640, 732), (704, 762), (716, 904), (284, 904)], True, .3)
        solid(c, skirt, MOON, LW, (-22, -8), True, lambda: moon_crack(c, 320, 680, 772, 832, 65, 4))
    # dark arms with clawed hands
    L_sh, R_sh = (394, 480), (606, 480)
    L_el  = ALPHA_POSE.get('L_el', (lerp(300, 258, a), lerp(452, 534, a)))
    L_pw  = ALPHA_POSE.get('L_pw', (lerp(276, 240, a), lerp(286, 418, a)))
    R_el  = ALPHA_POSE.get('R_el', (lerp(700, 762, a), lerp(452, 390, a)))
    R_pw  = ALPHA_POSE.get('R_pw', (lerp(724, 804, a), lerp(286, 218, a)))
    limb(c, [L_sh, L_el, L_pw], [56, 46, 38], VDARK, 12)
    limb(c, [R_sh, R_el, R_pw], [56, 46, 38], VDARK, 12)
    for px_, py_, sx_ in ((L_pw[0], L_pw[1], -1), (R_pw[0], R_pw[1], 1)):
        for k in range(4):
            claw(c, px_ + sx_ * k * 11, py_ - k * 7,
                 sx_ * (58 + k * 22) + 20, 26, 6, [AMB_L, AMB, AMB_D], .15 * sx_, 5)
    # --- head: THE ECLIPSE – pure black disc, violet corona ring, angry almond eyes, violet grin ---
    hx, hy = 500, 268
    hr = 142
    c.save()
    c.translate(hx, hy + 40)
    c.scale(HEAD_K, HEAD_K)
    c.translate(-hx, -hy - 40)
    corona_a = .66 + .34 * a
    ring_r = hr + 16 + 10 * a   # corona ring radius

    # 1. Soft violet outer glow (3 layers)
    halo(c, hx, hy, ring_r * 2.4, .52 * corona_a, 0xFF5A28AA)
    halo(c, hx, hy, ring_r * 1.56, .76 * corona_a, 0xFF9A68EE)
    halo(c, hx, hy, ring_r * 1.14, .92 * corona_a, 0xFFD8C8FF)

    # 2. Black glossy head disc (drawn after outer glow)
    head_p = oval(hx, hy, hr, hr)
    def ecdeco():
        c.drawOval(skia.Rect.MakeLTRB(hx - hr * .54, hy - hr * .74, hx + hr * .18, hy - hr * .14),
                   paint(alpha(0xFF3A2E50, .36)))
    solid(c, head_p, [0xFF1C1828, 0xFF0A0814, 0xFF04020A], LW, (-10, -8), True, ecdeco)

    # 3. Bright corona ring (drawn OVER the head edge)
    c.drawCircle(hx, hy, ring_r + 2, paint(alpha(0xFFCCB0FF, .68 * corona_a), 24))  # soft glow
    c.drawCircle(hx, hy, ring_r, paint(0xFFECDEFF, 13))  # crisp ring (thicker for board readability)
    # short radial streamers
    for k in range(20):
        ang = k / 20 * math.tau + br * .05
        fl = (20 + 14 * a) * (1 + .30 * math.sin(t * 4.6 + k * .88))
        c.drawLine(hx + ring_r * math.cos(ang), hy + ring_r * math.sin(ang),
                   hx + (ring_r + fl) * math.cos(ang), hy + (ring_r + fl) * math.sin(ang),
                   paint(alpha(0xFFDDC8FF, .56 * corona_a), 2 + k % 2))

    # 4. Big angry almond eyes - pale violet-white glow, inner corners LOW (V-angry)
    e_r = 40 * EYE_K
    for sx_ in (-1, 1):
        ex = hx + sx_ * 60
        ey_b = hy - 34
        c.save()
        c.translate(ex, ey_b)
        c.rotate(-sx_ * 26)
        halo(c, 0, 0, 64, .45 + .3 * a, 0xFFB890FF)
        eye = smooth([(-50, 4), (-26, -16), (8, -20), (50, -6), (30, 14), (-12, 20)], True, .7)
        c.drawPath(eye, rad(0, 0, 52, [0xFFFFFFFF, 0xFFF8EEFF, 0xFFD8B0FF, 0xFF9A50D8], [0, .35, .75, 1]))
        c.drawPath(eye, paint(INKB, 5))
        c.drawOval(skia.Rect.MakeLTRB(-6, -14, 6, 14), paint(0xFF2A0840))
        c.restore()
        # heavy brow wedge pressing down on the inner corner
        c.drawPath(smooth([(hx + sx_ * 14, hy - 52), (hx + sx_ * 112, hy - 96),
                           (hx + sx_ * 118, hy - 80), (hx + sx_ * 20, hy - 34)], True, .2),
                   paint(0xFF02010A))
        if P._rec is not None:
            P._rec.append((ex, ey_b, e_r))

    # 5. Wide crescent grin glowing violet-pink, black jagged fangs cut into it
    gw = 112
    gy0 = hy + 30
    d = 30 + 42 * a
    top, bot = [], []
    for k in range(13):
        u = k / 12 * 2 - 1
        top.append((hx + gw * u, gy0 - 34 * u * u))
        bot.append((hx + gw * u * .96, gy0 + d * (1 - u * u) + 6 - 34 * u * u))
    ml = top + bot[::-1]
    mp = smooth(ml, True, .2)
    halo(c, hx, gy0 + d * .4, 84 + 26 * a, .4 + .3 * a, 0xFFE070FF)
    c.drawPath(mp, rad(hx, gy0 + d * .3, gw, [0xFFFFFFFF, 0xFFFFD8FF, 0xFFE070F0, 0xFF9A30C8], [0, .3, .7, 1]))
    c.save()
    c.clipPath(mp, skia.ClipOp.kIntersect, True)
    blk = paint(0xFF04020A)
    n = 7
    for k in range(n):
        u0, u1 = k / n * 2 - 1, (k + 1) / n * 2 - 1
        um = (u0 + u1) / 2
        x0, x1, xm = hx + gw * u0, hx + gw * u1, hx + gw * um
        yt0, yt1 = gy0 - 34 * u0 * u0 - 4, gy0 - 34 * u1 * u1 - 4
        tl = (16 + 14 * a) * (1.25 - .5 * abs(um))
        c.drawPath(smooth([(x0, yt0), (xm, gy0 - 34 * um * um + tl), (x1, yt1)], True, .05), blk)
    for k in range(n - 1):
        u0, u1 = (k + .5) / n * 2 - 1, (k + 1.5) / n * 2 - 1
        um = (u0 + u1) / 2
        x0, x1, xm = hx + gw * u0, hx + gw * u1, hx + gw * um
        yb = lambda u: gy0 + d * (1 - u * u) + 10 - 34 * u * u
        tl = (13 + 12 * a) * (1.2 - .5 * abs(um))
        c.drawPath(smooth([(x0, yb(u0)), (xm, yb(um) - tl), (x1, yb(u1))], True, .05), blk)
    c.restore()
    c.drawPath(mp, paint(INKB, 5))
    c.restore()


# ---------------------------------------------------------------- silver = SUN PAWN
def silver(c, t, a):
    """Stockfish's sun pawn: warm glowing gold pawn shape with a worried face"""
    SUN   = [0xFFFFFFFF, 0xFFFFF0A0, 0xFFFFD030]
    SUN_D = [0xFFFFF0A0, 0xFFFFBB20, 0xFFCC7800]
    base(c, 245, 755, (282, 888, 718), [0xFFFFFCE0, 0xFFFFEA80, 0xFFFFBB20])
    # background sun glow
    halo(c, 500, 390, 310, .58 + .2 * math.sin(t * 2.4), 0xFFFFD030)
    # rotating rays
    for k in range(8):
        ang = k / 8 * math.tau + t * .4
        r0 = 182
        r1 = 236 + 18 * math.sin(t * 3.1 + k)
        c.drawLine(500 + r0 * math.cos(ang), 390 + r0 * math.sin(ang),
                   500 + r1 * math.cos(ang), 390 + r1 * math.sin(ang),
                   paint(alpha(0xFFFFE050, .55), 7))
    # pawn cone body
    cone = smooth([(440, 560), (560, 560), (590, 660), (630, 790), (676, 898),
                   (324, 898), (370, 790), (410, 660)], True, .6)
    def sh():
        c.drawRect(skia.Rect.MakeLTRB(310, 545, 690, 910),
                   lin((0, 560), (0, 910), [0xFFFFFF80, 0xFFFFD040, 0xFFFFB020], [0, .4, 1]))
        for k in range(3):
            x_ = 420 + k * 26
            c.drawLine(x_, 600, x_ - 40, 890, paint(0xAAFFFFFF, 10 - k * 3))
    solid(c, cone, SUN, LW, (-28, -8), True, sh)
    solid(c, box(330, 520, 340, 64, 30), SUN, LW, (-20, -8))
    # round warm-glowing head
    hd = oval(500, 382, 150, 150)
    def hdeco():
        c.drawOval(skia.Rect.MakeXYWH(400, 272, 80, 60), paint(0xCCFFFFFF))
    solid(c, hd, SUN, LW, (-28, -12), True, hdeco)
    # worried face
    for sx in (-1, 1):
        x_ = 500 + sx * 52
        c.drawCircle(x_, 394, 20, paint(INKB))
        c.drawCircle(x_ - 6, 388, 6, paint(0xFFFFFFFF))
        # worried brow (tilted inward toward nose)
        c.drawLine(x_ - 28 * sx, 354, x_ + 18 * sx, 366, paint(INKB, 11))
    # small downward-curve worried mouth
    c.drawPath(smooth([(470, 452), (500, 466), (530, 452)], False), paint(INKB, 9))
    # sparkle
    ph = (t * .7) % 2.4
    if ph < .6:
        k = math.sin(ph / .6 * math.pi)
        x_, y_ = 560, 300
        for an in (0, 90):
            c.save()
            c.translate(x_, y_)
            c.rotate(an + 45)
            c.drawOval(skia.Rect.MakeXYWH(-46 * k, -7 * k, 92 * k, 14 * k), paint(0xFFFFFFFF))
            c.restore()


# ---------------------------------------------------------------- public interface
KINDS = ('pup', 'prowler', 'howler', 'brute', 'alpha', 'silver')
FUNCS = dict(pup=pup, prowler=prowler, howler=howler, brute=brute, alpha=alpha_, silver=silver)
TOPS = dict(pup=240, prowler=56, howler=16, brute=322, alpha=-28, silver=200)
draw, sprite, EYES = P.monster_api(FUNCS, TOPS)

# the thumbnail: the crater crawler is the lightest monster (pale moon rock), so it bites the black queen
THUMB = dict(kind='pup', h=760, act=1., flip=True, mouth=(.0, -.52), whiten=.35, accent=0xFF7FF4FF)


def thumb_setup():
    """thumbnail-only look: bigger glowing eyes"""
    global EYE_K, EYE_GLOW
    EYE_K, EYE_GLOW = 1.25, .6


if __name__ == '__main__':
    import os
    os.makedirs('tmp', exist_ok=True)
    P.test_sheet(draw, KINDS, 'tmp/monsters.png')
    print('drawn tmp/monsters.png')
