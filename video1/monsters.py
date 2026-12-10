"""monsters.py - THE ART OF THIS VIDEO: "Chess, But My Pieces Are SPIDERS...".
The engine only uses the interface below (see README_ENGINE.md); everything else is free.

INTERFACE (used by engine.py, render.py, make_thumbs.py, check.py)
  KINDS = ('pup', 'prowler', 'howler', 'brute', 'alpha', 'silver')
  draw(c, kind, x, yb, h, t, act=0., flip=False), sprite(kind, t, act=0., px=300), TOPS, EYES, weye(...), THUMB, thumb_setup()
  python monsters.py  -> tmp/monsters.png

THIS THEME
  pup     = JUMPING SPIDER   (pawn)   small, fuzzy white, two HUGE front eyes, cyan fangs, front legs raised
  prowler = TRAPDOOR SPIDER  (knight) bursts out of a white silk burrow tower, its soil trapdoor flipped open
  howler  = BLACK WIDOW      (bishop) tall pearl teardrop abdomen with a red hourglass, very long thin legs, shoots webs
  brute   = TARANTULA        (rook)   wide, heavy and hairy, thick legs with orange knee bands, big fangs
  alpha   = GOLIATH QUEEN    (queen)  biggest, rears up tall, gold queen crown, 8 red eyes, huge fangs
  silver  = BUG SPRAY PAWN   (Stockfish) black pawn with a worried face, a bug spray can and a lime-green mist
"""
import math, random
import skia
from fx import *
import artkit as P
from artkit import (INKB, IVORY, LW, GOLD, CLAW, smooth, lin, rad, halo, box, solid, limb, base,
                    blink_at, twitch, rot, oval, shag, strokes, claw, fang, mouth_hole, claw_marks)
from artkit import eye as _p_eye

# glow colour of this theme: spider red (eyes + the claw marks of every power hit)
AMB, AMB_L, AMB_D = 0xFFFF3B4A, 0xFFFFC2C8, 0xFF9A0E1E
P.AMB, P.AMB_L, P.AMB_D = AMB, AMB_L, AMB_D
P.IRIS['spider'] = [0xFFFFE8EA, 0xFFFF6A78, 0xFFD0182E, 0xFF5A0610]

# ---- palette (my side is LIGHT) ------------------------------------
JUMP   = [0xFFFFFFFF, 0xFFE8EDF3, 0xFF9AA6B8]
JUMP_L = [0xFFF2F4F8, 0xFFC2CAD6, 0xFF6E7A8E]
CYAN   = [0xFFC8FFF6, 0xFF4FD8E8, 0xFF16708E]
SILK   = [0xFFFFFFFF, 0xFFEFEDE6, 0xFFB8B0A0]
SOIL   = [0xFFC9A676, 0xFF946E44, 0xFF56401F]
TRAP   = [0xFFFBF0DA, 0xFFDCC39A, 0xFF927248]
TRAP_L = [0xFFEADBBE, 0xFFC2A478, 0xFF7A5C36]
PEARL  = [0xFFFFFFFF, 0xFFE6E2EE, 0xFF8E88A2]
WLEG   = [0xFFD8D4E2, 0xFF8E88A2, 0xFF46405A]
TARA   = [0xFFFFFBF2, 0xFFE6D8BE, 0xFF9C866A]
TARA_L = [0xFFF0E6D2, 0xFFC8B494, 0xFF7C664A]
KNEE   = 0xFFFF9A3C
GOL    = [0xFFFAF6FF, 0xFFDCD0F0, 0xFF8A78A8]
GOL_L  = [0xFFEDE6F8, 0xFFBCAED6, 0xFF6C5A8A]
RED    = [0xFFFF8A96, 0xFFE81E36, 0xFF8A0818]
SPRAY  = 0xFFB8F04A

# thumbnail-only switches (the video art never changes them)
EYE_K = 1.
FANG_K = 1.


def eye(c, x, y, r, look=(0, 0), lid=0., tilt=1, glow=1., blink=0., style=None, brow=None):
    """artkit.eye with the red spider iris"""
    _p_eye(c, x, y, r * EYE_K, look, lid, tilt, glow, blink, style or 'spider', brow)


def weye(c, x, y, r, look, a, tilt, t, seed):
    """a glowing red spider eye (render.py: eyes glowing in the dark)"""
    eye(c, x, y, r, look, .5 + .3 * a, tilt, 1.3 + .6 * a, blink_at(t, seed), 'spider', [0xFFE6E2EE, 0xFF8E88A2])


# ---------------------------------------------------------------- shared spider parts
def leg(c, pts, w, cols, hair=0., band=None, lw=9.):
    """a jointed spider leg through pts (root, knee, ankle, foot); hair = bristle length; band = knee band colour"""
    ws = [w * k for k in (1, .86, .66, .44, .34)][:len(pts)]
    if hair:
        for (a, b), (w0, w1) in zip(zip(pts, pts[1:]), zip(ws, ws[1:])):
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            nx, ny = -uy, ux
            n = max(2, int(L / 20))
            for i in range(n):
                u = (i + .5) / n
                px, py = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
                wd = lerp(w0, w1, u)
                for s in (-1, 1):
                    c.drawLine(px + nx * s * wd * .7, py + ny * s * wd * .7,
                               px + nx * s * (wd + hair) + ux * hair * .5, py + ny * s * (wd + hair) + uy * hair * .5, paint(INKB, 6))
    for k in range(4):
        try:
            limb(c, [(x + .37 * k, y + .29 * k) for x, y in pts], ws, cols, lw, True)
            break
        except RuntimeError:          # skia's path union can fail on rare shapes: nudge the points and retry
            continue
    else:
        for (p, q), w0 in zip(zip(pts, pts[1:]), ws):
            c.drawLine(p[0], p[1], q[0], q[1], paint(INKB, w0 * 2 + lw * 2))
            c.drawLine(p[0], p[1], q[0], q[1], paint(cols[1], w0 * 2))
    if band:
        for p, wd in list(zip(pts, ws))[1:3]:
            c.drawCircle(p[0], p[1], wd * .98, paint(band))
            c.drawCircle(p[0], p[1], wd * .98, paint(INKB, 5))
            c.drawCircle(p[0] - wd * .3, p[1] - wd * .35, wd * .3, paint(0x66FFFFFF))


def chelicerae(c, x, y, rx, ry, op, cols, fl):
    """the two bulging jaws with curved fangs; op 0..1 spreads them open"""
    for s in (-1, 1):
        cx = x + s * (rx * .92 + op * rx * .55)
        solid(c, oval(cx, y, rx, ry), cols, LW, (-10 * s, -6))
        f = fl * FANG_K * (1 + .35 * op)
        fang(c, cx + s * rx * .1, y + ry * .62, f, -s * f * .3, f * .2)


def eye_row(c, x, y, sp, r, n, t, seed, look=(0, 0)):
    """n small secondary eyes in an arc"""
    for i in range(n):
        u = (i / (n - 1) - .5) * 2 if n > 1 else 0
        eye(c, x + u * sp, y + abs(u) * r * 1.2, r, look, 0, 1, .8, blink_at(t, seed + i))


def silk(c, pts, a=.9, wd=4):
    c.drawPath(smooth(pts, False, .4), paint(alpha(0xFFFFFFFF, a), wd))


def web_burst(c, x, y, R, a, seed=3):
    """a white web net flying out (the freeze power)"""
    if a <= .05: return
    rr = random.Random(seed)
    c.saveLayerAlpha(None, int(255 * clamp(a * 1.4)))
    n = 8
    ang = [i / n * math.tau + rr.uniform(-.15, .15) for i in range(n)]
    for an in ang:
        c.drawLine(x, y, x + math.cos(an) * R, y + math.sin(an) * R, paint(0xEEFFFFFF, 5))
    for ring in (.35, .6, .85):
        pts = [(x + math.cos(an) * R * ring, y + math.sin(an) * R * ring) for an in ang]
        for p, q in zip(pts, pts[1:] + pts[:1]):
            m = ((p[0] + q[0]) / 2 + (x - (p[0] + q[0]) / 2) * .12, (p[1] + q[1]) / 2 + (y - (p[1] + q[1]) / 2) * .12)
            c.drawPath(smooth([p, m, q], False), paint(0xDDFFFFFF, 4))
    c.restore()


# ---------------------------------------------------------------- pup = JUMPING SPIDER
def pup(c, t, a):
    """pawn: a small fuzzy white jumping spider, two huge front eyes, cyan jaws; act = springs up, front legs high"""
    br = math.sin(t * 2.4)
    base(c, 250, 750, (285, 888, 715), JUMP)
    c.drawOval(skia.Rect.MakeLTRB(300, 872, 700, 904), paint(0x3A20102A))
    up = 70 * a
    # back legs (behind the body)
    for sx in (-1, 1):
        for k in range(2):
            r = (500 + sx * 120, 790 - up + k * 26)
            kn = (500 + sx * (190 + k * 20), 690 - up * .6 + k * 40)
            an = (500 + sx * (238 + k * 14), 780 - up * .3 + k * 40)
            ft = (500 + sx * (244 + k * 18), 888 if k == 0 else 960)
            leg(c, [r, kn, an, ft], 30, JUMP_L, 7, 0xFF56627A)
    # abdomen behind the head
    ab = shag([(500, 548 - up), (640, 600 - up), (670, 700 - up), (600, 770 - up), (400, 770 - up), (330, 700 - up), (360, 600 - up)],
              40, 12, (0, .3), 11)
    solid(c, ab, JUMP, LW, (-22, -8), True,
          lambda: (strokes(c, 340, 540 - up, 660, 770 - up, 30, 14, 3),
                   c.drawPath(smooth([(420, 610 - up), (500, 590 - up), (580, 610 - up)], False), paint(0x5A9AA6B8, 16))))
    # head (cephalothorax), breathing a little
    hy = 760 - up + 3 * br
    hd = shag([(500, hy - 135), (645, hy - 110), (690, hy), (650, hy + 100), (500, hy + 120), (350, hy + 100), (310, hy), (355, hy - 110)],
              46, 10, (0, .35), 5)
    solid(c, hd, JUMP, LW, (-24, -10), True, lambda: strokes(c, 320, hy - 130, 680, hy + 110, 34, 13, 8))
    # front legs: raised (jumping spiders wave them), higher in action
    for sx in (-1, 1):
        r = (500 + sx * 150, hy + 50)
        kn = (500 + sx * (205 + 15 * a), hy - 150 - 60 * a)
        an = (500 + sx * (240 + 10 * a), hy - 250 - 60 * a)
        ft = (500 + sx * (262 - 10 * a), hy - 190 - 120 * a)
        leg(c, [r, kn, an, ft], 32, JUMP_L, 8, 0xFF56627A)
    # jaws
    chelicerae(c, 500, hy + 108, 40, 46, a, CYAN, 26)
    # eyes: two HUGE main eyes, two side eyes, two small top eyes
    bl = blink_at(t, 1)
    eye(c, 434, hy - 6, 60, (0, .2), .35 + .25 * a, 1, 1., bl, None, [JUMP[0], JUMP[2]])
    eye(c, 566, hy - 6, 60, (0, .2), .35 + .25 * a, -1, 1., bl, None, [JUMP[0], JUMP[2]])
    eye(c, 352, hy - 30, 24, (0, 0), 0, 1, .8, bl)
    eye(c, 648, hy - 30, 24, (0, 0), 0, -1, .8, bl)
    eye(c, 420, hy - 98, 15, (0, 0), 0, 1, .7, bl)
    eye(c, 580, hy - 98, 15, (0, 0), 0, -1, .7, bl)


# ---------------------------------------------------------------- prowler = TRAPDOOR SPIDER
def prowler(c, t, a):
    """knight: bursts out of a white silk burrow tower, soil trapdoor flipped open; act = lunges out, fangs wide"""
    br = math.sin(t * 2.)
    base(c, 240, 760, (280, 888, 720), SILK)
    c.drawOval(skia.Rect.MakeLTRB(290, 872, 710, 904), paint(0x3A20102A))
    # the burrow: a silk tube, slightly wider at the foot
    tube_p = smooth([(372, 470), (628, 470), (650, 640), (690, 900), (310, 900), (350, 640)], True, .3)
    def tdeco():
        c.drawRect(skia.Rect.MakeLTRB(300, 460, 700, 910), lin((300, 0), (700, 0), [SILK[0], SILK[1], SILK[2]]))
        rr = random.Random(4)
        for i in range(14):
            x = rr.uniform(330, 670)
            silk(c, [(x, rr.uniform(480, 560)), (x + rr.uniform(-40, 40), rr.uniform(650, 750)), (x + rr.uniform(-30, 30), 900)], .9, 5)
            c.drawLine(x - 5, 500, x - 5 + rr.uniform(-60, 60), 890, paint(0x18000000, 4))
        for y in (560, 690, 810):
            c.drawPath(smooth([(330, y), (500, y + 18), (680, y)], False), paint(0x30907A60, 7))
    solid(c, tube_p, SILK, LW, (-24, -8), True, tdeco)
    # the trapdoor lid, hinged on the left rim, flipped up
    c.save()
    c.translate(372, 470)
    c.rotate(-118 + 10 * a)
    lid = oval(130, 0, 135, 30)
    solid(c, lid, SOIL, LW, (-8, -6), True, lambda: [c.drawCircle(60 + 30 * k, (k % 2) * 10 - 5, 8, paint(0x66324A1A)) for k in range(6)])
    c.drawPath(smooth([(10, 6), (130, 30), (250, 6)], False), paint(0xCCFFFFFF, 7))      # silk lining
    c.restore()
    # the dark hole
    hole = oval(500, 470, 136, 34)
    c.drawPath(hole, paint(INKB, LW * 2))
    c.drawPath(hole, lin((0, 440), (0, 500), [0xFF0E0A10, 0xFF2A2026]))
    # the spider bursting out, leaning right (knight-like silhouette)
    c.save()
    c.translate(500, 470)
    c.scale(1.6, 1.6)
    c.translate(-500, -470)
    dx, dy = 40 * a, -70 * a
    cx, cy = 530 + dx, 340 + dy + 4 * br
    # back legs gripping the rim
    for sx, k in ((-1, 0), (-1, 1), (1, 1)):
        r = (cx + sx * 80, cy + 70)
        kn = (cx + sx * (170 + 30 * k), cy - 30 + 40 * k)
        ft = (500 + sx * (150 + 20 * k), 470 + 10 * k)
        leg(c, [r, kn, ft], 30, TRAP_L, 6)
    # body (cephalothorax), glossy and a bit hairy at the edge
    body = shag([(cx - 120, cy + 20), (cx - 90, cy - 90), (cx + 10, cy - 125), (cx + 110, cy - 80), (cx + 140, cy + 20),
                 (cx + 90, cy + 110), (cx - 60, cy + 120)], 40, 8, (0, .3), 9)
    solid(c, body, TRAP, LW, (-22, -10), True,
          lambda: c.drawPath(smooth([(cx - 60, cy - 70), (cx + 10, cy - 95), (cx + 80, cy - 60)], False), paint(0x40FFFFFF, 14)))
    # front legs reaching out to the right and up (the ambush)
    for k, (kx, ky, fx, fy) in enumerate(((cx + 210, cy - 160, cx + 300, cy - 40), (cx + 190, cy - 30, cx + 290, cy + 120))):
        r = (cx + 90, cy + 20 + k * 40)
        kn = (kx + 30 * a, ky - 60 * a)
        an = (lerp(kx, fx, .55) + 40 * a, lerp(ky, fy, .4) - 60 * a)
        ft = (fx + 40 * a, fy - 40 * a)
        leg(c, [r, kn, an, ft], 32, TRAP_L, 7)
        claw(c, ft[0], ft[1], 70 - 40 * a, 26, 7, CLAW, .2, 5)
    leg(c, [(cx - 70, cy + 40), (cx - 200, cy - 60), (cx - 250, cy + 20), (cx - 220, cy + 120)], 30, TRAP_L, 6)
    # jaws + eyes
    chelicerae(c, cx + 10, cy + 95, 40, 44, a, TRAP_L, 40)
    bl = blink_at(t, 2)
    eye(c, cx - 44, cy - 34, 40, (.3, .2), .5 + .3 * a, 1, 1., bl, None, [TRAP[0], TRAP[2]])
    eye(c, cx + 50, cy - 34, 40, (.3, .2), .5 + .3 * a, -1, 1., bl, None, [TRAP[0], TRAP[2]])
    eye_row(c, cx + 3, cy - 92, 70, 13, 4, t, 3)
    c.restore()


# ---------------------------------------------------------------- howler = BLACK WIDOW
def howler(c, t, a):
    """bishop: tall pearl teardrop abdomen with a red hourglass, very long thin legs; act = front legs up, web bursts out"""
    br = math.sin(t * 2.2)
    base(c, 260, 740, (295, 888, 705), PEARL)
    c.drawOval(skia.Rect.MakeLTRB(300, 872, 700, 904), paint(0x3A20102A))
    # silk threads from the body down to the base (it hangs in its web)
    for x0, x1 in ((470, 330), (530, 670), (500, 500)):
        silk(c, [(x0, 640), ((x0 + x1) / 2, 780), (x1, 892)], .85, 4)
    cy = 600 + 4 * br
    # the long thin legs: high arched knees, feet far out on the board
    for sx in (-1, 1):
        for k in range(4):
            if k == 0 and a > 0: continue
            r = (500 + sx * 55, cy + 10 + k * 12)
            kn = (500 + sx * (170 + k * 30), cy - 210 + k * 70)
            an = (500 + sx * (300 + k * 30), cy - 80 + k * 70)
            ft = (500 + sx * (330 + k * 34), 900 + k * 40)
            leg(c, [r, kn, an, ft], 17, WLEG, 6)
    # abdomen: a big glossy teardrop pointing up (the bishop's mitre)
    ab = smooth([(500, 30), (590, 150), (668, 300), (660, 440), (580, 540), (500, 560), (420, 540), (340, 440), (332, 300), (410, 150)], True, .9)
    def adeco():
        hg = smooth([(462, 300), (538, 300), (512, 360), (546, 430), (454, 430), (488, 360)], True, .2)
        c.drawPath(hg, paint(INKB, 12))
        c.drawPath(hg, lin((0, 300), (0, 430), RED))
        c.drawOval(skia.Rect.MakeLTRB(400, 140, 460, 290), paint(0x99FFFFFF))
    solid(c, ab, PEARL, LW, (-30, -8), True, adeco)
    # cephalothorax (small head below the abdomen)
    hd = oval(500, cy, 96, 72)
    solid(c, hd, PEARL, LW, (-14, -8), True)
    # the front legs: raised high in action, web bursting from them
    if a > 0:
        for sx in (-1, 1):
            r = (500 + sx * 60, cy + 10)
            kn = (500 + sx * 190, cy - 200 - 60 * a)
            an = (500 + sx * 330, cy - 330 - 40 * a)
            ft = (500 + sx * 390, cy - 300 - 20 * a)
            leg(c, [r, kn, an, ft], 17, WLEG, 6)
            web_burst(c, ft[0] + sx * 20, ft[1] - 20, 120 * a, a, 5 + sx)
    chelicerae(c, 500, cy + 62, 26, 30, a, PEARL, 26)
    bl = blink_at(t, 3)
    eye(c, 462, cy - 6, 30, (0, .2), .55 + .3 * a, 1, 1., bl, None, [PEARL[0], PEARL[2]])
    eye(c, 538, cy - 6, 30, (0, .2), .55 + .3 * a, -1, 1., bl, None, [PEARL[0], PEARL[2]])
    eye_row(c, 500, cy - 52, 50, 10, 4, t, 6)


# ---------------------------------------------------------------- brute = TARANTULA
def tarantula(c, t, a, cols=TARA, cols_l=TARA_L, lift=0.):
    br = math.sin(t * 1.8)
    c.save()
    c.translate(0, -lift)
    rear = 90 * a
    # back legs: wide and heavy, hairy, orange knee bands
    for sx in (-1, 1):
        for k in range(3):
            r = (500 + sx * (150 - k * 10), 720 + k * 28)
            kn = (500 + sx * (215 + k * 25), 520 + k * 80 - rear * (.25 if k == 0 else 0))
            an = (500 + sx * (300 - k * 5), 600 + k * 110)
            ft = (500 + sx * (318 + k * 6), 900 + k * 50 + lift)
            leg(c, [r, kn, an, ft], 34, cols_l, 9, KNEE)
    # abdomen behind
    ab = shag([(500, 455), (650, 480), (730, 560), (700, 660), (500, 700), (300, 660), (270, 560), (350, 480)], 54, 16, (0, .3), 21)
    solid(c, ab, cols, LW, (-24, -10), True, lambda: strokes(c, 280, 450, 720, 700, 50, 18, 6))
    # cephalothorax in front, rising when it rears up
    cy = 700 - rear + 3 * br
    ce = shag([(500, cy - 130), (640, cy - 110), (700, cy), (650, cy + 120), (500, cy + 150), (350, cy + 120), (300, cy), (360, cy - 110)],
              50, 14, (0, .35), 7)
    def cdeco():
        strokes(c, 300, cy - 130, 700, cy + 150, 40, 16, 9)
        for an in range(-60, 61, 30):                     # the star pattern on its back
            c.drawLine(500, cy - 40, 500 + math.sin(math.radians(an)) * 140, cy - 40 - math.cos(math.radians(an)) * 80 + 60, paint(0x2A6A5030, 10))
    solid(c, ce, cols, LW, (-24, -10), True, cdeco)
    # front legs (+ pedipalps): raised and clawing in action
    for sx in (-1, 1):
        r = (500 + sx * 140, cy + 50)
        kn = (500 + sx * (225 + 25 * a), cy - 70 - 200 * a)
        an = (500 + sx * (280 + 15 * a), cy + 10 - 230 * a)
        ft = (500 + sx * (275 - 10 * a), cy + 220 - 300 * a + lift * (1 - a))
        leg(c, [r, kn, an, ft], 40, cols_l, 10, KNEE)
        if a > .3: claw(c, ft[0], ft[1], -90 - sx * 20, 34, 9, CLAW, .25 * sx, 6)
    # open mouth (action), jaws and fangs
    if a > .05:
        mouth_hole(c, [(440, cy + 120), (560, cy + 120), (548, cy + 120 + 70 * a), (500, cy + 128 + 90 * a), (452, cy + 120 + 70 * a)],
                   cy + 110, cy + 210)
    chelicerae(c, 500, cy + 112, 54, 56, a, cols_l, 52)
    # eyes: two angry main eyes + a row of small ones
    bl = blink_at(t, 4)
    eye(c, 448, cy - 20, 40, (0, .25), .6 + .25 * a, 1, 1., bl, None, [cols[0], cols[2]])
    eye(c, 552, cy - 20, 40, (0, .25), .6 + .25 * a, -1, 1., bl, None, [cols[0], cols[2]])
    eye_row(c, 500, cy - 78, 80, 13, 4, t, 8)
    c.restore()


def brute(c, t, a):
    """rook: a wide, heavy, hairy tarantula; act = rears up, front legs high, fangs wide"""
    base(c, 200, 800, (240, 888, 760), TARA)
    c.drawOval(skia.Rect.MakeLTRB(250, 870, 750, 906), paint(0x3A20102A))
    tarantula(c, t, a)


# ---------------------------------------------------------------- alpha = GOLIATH QUEEN
def alpha_(c, t, a):
    """queen: the Goliath Queen - biggest, rears up tall, gold crown, 8 red eyes, huge fangs; act = mouth wide, legs up"""
    br = math.sin(t * 2.)
    base(c, 170, 830, (230, 888, 770), GOL)
    c.drawOval(skia.Rect.MakeLTRB(240, 868, 760, 906), paint(0x3A20102A))
    # back legs on the ground
    for sx in (-1, 1):
        for k in range(3):
            r = (500 + sx * (120 - k * 8), 640 + k * 50)
            kn = (500 + sx * (260 + k * 40), 470 + k * 90)
            an = (500 + sx * (380 + k * 30), 640 + k * 70)
            ft = (500 + sx * (400 + k * 25), 890 + k * 50)
            leg(c, [r, kn, an, ft], 38, GOL_L, 10, 0xFFC77DFF)
    # abdomen low behind
    ab = shag([(500, 600), (660, 630), (740, 740), (680, 870), (500, 900), (320, 870), (260, 740), (340, 630)], 56, 16, (0, .3), 31)
    solid(c, ab, GOL, LW, (-24, -10), True, lambda: strokes(c, 270, 600, 730, 900, 50, 18, 12))
    # the tall upright body (cephalothorax), rearing up
    cy = 420 - 30 * a + 4 * br
    ce = shag([(500, cy - 230), (640, cy - 190), (690, cy - 40), (660, cy + 150), (580, cy + 260), (420, cy + 260), (340, cy + 150),
               (310, cy - 40), (360, cy - 190)], 60, 14, (0, .35), 13)
    def cdeco():
        strokes(c, 310, cy - 230, 690, cy + 260, 50, 18, 14)
        c.drawPath(smooth([(400, cy + 160), (500, cy + 200), (600, cy + 160)], False), paint(0x406C5A8A, 14))
    solid(c, ce, GOL, LW, (-26, -10), True, cdeco)
    # the gold crown (5 points with balls, like the queen piece)
    cr_y = cy - 215
    pts = []
    for i in range(5):
        u = i / 4
        x = 390 + 220 * u
        pts += [(x, cr_y - 90 - 20 * (1 - abs(u - .5) * 2)), (x + (27 if i < 4 else 0), cr_y - 30)]
    crown = skia.Path()
    crown.moveTo(380, cr_y + 20)
    for p in pts[:-1]: crown.lineTo(*p)
    crown.lineTo(620, cr_y + 20)
    crown.close()
    solid(c, crown, GOLD, 12, (-10, -6))
    for i in range(5):
        u = i / 4
        x = 390 + 220 * u
        y = cr_y - 90 - 20 * (1 - abs(u - .5) * 2)
        c.drawCircle(x, y, 17, paint(INKB))
        c.drawCircle(x, y, 11, paint(GOLD[0]))
    c.drawCircle(500, cr_y - 8, 14, paint(INKB))
    c.drawCircle(500, cr_y - 8, 9, paint(0xFFFF3B4A))
    # front legs: up and spread like arms, higher in action
    for sx in (-1, 1):
        r = (500 + sx * 150, cy + 60)
        kn = (500 + sx * (300 + 20 * a), cy - 40 - 140 * a)
        an = (500 + sx * (400 + 10 * a), cy - 140 - 140 * a)
        ft = (500 + sx * (380 - 30 * a), cy - 280 - 60 * a)
        leg(c, [r, kn, an, ft], 40, GOL_L, 10, 0xFFC77DFF)
        claw(c, ft[0], ft[1], -100 + sx * 40, 40, 10, CLAW, .25 * sx, 6)
    # mouth (open in action) and the huge fangs
    my = cy + 170
    if a > .05:
        mouth_hole(c, [(430, my), (570, my), (556, my + 80 * a), (500, my + 100 * a), (444, my + 80 * a)], my - 10, my + 110)
    chelicerae(c, 500, my - 6, 58, 66, a, GOL_L, 64)
    bl = blink_at(t, 5)
    eye(c, 446, cy + 10, 46, (0, .25), .6 + .3 * a, 1, 1., bl, None, [GOL[0], GOL[2]])
    eye(c, 554, cy + 10, 46, (0, .25), .6 + .3 * a, -1, 1., bl, None, [GOL[0], GOL[2]])
    eye_row(c, 500, cy - 62, 90, 15, 4, t, 9)
    eye(c, 376, cy + 40, 18, (0, 0), 0, 1, .8, bl)
    eye(c, 624, cy + 40, 18, (0, 0), 0, -1, .8, bl)


# ---------------------------------------------------------------- silver = BUG SPRAY PAWN
def silver(c, t, a):
    """Stockfish's pawn in the final battle: a black pawn with a worried face, a bug spray can and lime mist"""
    pul = .5 + .5 * math.sin(t * 2.6)
    halo(c, 500, 560, 330, .38 + .14 * pul, SPRAY)
    base(c, 245, 755, (282, 888, 718), P.BLACK)
    cone = smooth([(440, 560), (560, 560), (590, 660), (630, 790), (676, 898), (324, 898), (370, 790), (410, 660)], True, .6)
    solid(c, cone, P.BLACK, LW, (-28, -8), True)
    solid(c, box(330, 520, 340, 64, 30), P.BLACK, LW, (-20, -8))
    solid(c, oval(500, 382, 150, 150), P.BLACK, LW, (-28, -12), True)
    # worried face
    for sx in (-1, 1):
        x_ = 500 + sx * 52
        c.drawCircle(x_, 394, 24, paint(0xFFFFFFFF))
        c.drawCircle(x_ + sx * 2, 398, 12, paint(INKB))
        c.drawLine(x_ - 28 * sx, 350, x_ + 18 * sx, 362, paint(0xFFE6E2EE, 11))
    c.drawPath(smooth([(466, 456), (500, 444), (534, 456)], False), paint(0xFFE6E2EE, 9))
    # the bug spray can, strapped to its side
    cx, cy = 640, 690
    can = box(cx - 52, cy - 120, 104, 230, 24)
    def cdeco():
        c.drawRect(skia.Rect.MakeLTRB(cx - 60, cy - 50, cx + 60, cy + 50), paint(SPRAY))
        c.drawLine(cx - 40, cy - 20, cx + 30, cy + 30, paint(INKB, 9))     # a crossed-out bug on the label
        c.drawLine(cx + 30, cy - 20, cx - 40, cy + 30, paint(INKB, 9))
    solid(c, can, [0xFFFFFFFF, 0xFFE4E8EE, 0xFF9AA2B0], 12, (-12, -6), True, cdeco)
    solid(c, box(cx - 30, cy - 160, 60, 46, 12), [0xFF6A6470, 0xFF2E2A34, 0xFF141118], 10, (-6, -4))
    # mist puffs from the nozzle
    for k in range(4):
        ph = (t * .9 + k / 4) % 1
        x_, y_ = cx + 50 + ph * 160, cy - 150 - ph * 60 + math.sin(ph * 6 + k) * 10
        c.drawCircle(x_, y_, 14 + 40 * ph, paint(alpha(SPRAY, .55 * (1 - ph))))


# ---------------------------------------------------------------- public interface
KINDS = ('pup', 'prowler', 'howler', 'brute', 'alpha', 'silver')
FUNCS = dict(pup=pup, prowler=prowler, howler=howler, brute=brute, alpha=alpha_, silver=silver)
TOPS = dict(pup=490, prowler=10, howler=25, brute=435, alpha=40, silver=225)
draw, sprite, EYES = P.monster_api(FUNCS, TOPS)

# the thumbnail: the white tarantula bites the black queen
THUMB = dict(kind='brute', h=800, act=.45, flip=True, mouth=(.0, -.40), whiten=.3, accent=0xFFFF3B4A)


def thumb_setup():
    """thumbnail-only look: bigger eyes and fangs"""
    global EYE_K, FANG_K
    EYE_K, FANG_K = 1.2, 1.25


if __name__ == '__main__':
    import os
    os.makedirs('tmp', exist_ok=True)
    P.test_sheet(draw, KINDS, 'tmp/monsters.png')
    print('drawn tmp/monsters.png')
