"""artkit: the shared drawing kit for monster art (monsters.py). Every monster lives in a 1000 x 1100 box with the bottom
of its stone base at y = 1060 (x = 500 is the centre); monsters.py scales that box to any size.

Shapes     smooth(pts) poly(pts) oval(x, y, rx, ry) box(x, y, w, h, r) shag(pts, n, amp) (furry/spiky outline) tube(curve(pts))
           tuft(...) feather(...) rot(pts, an, cx, cy) moved(pts, dx, dy) ellipse_pts(...)
Paint      solid(c, path, cols3) (outline + 3-tone gradient + shade + shine, the house look)  lin(...)  rad(...)  halo(...)
Parts      limb(c, pts, widths, cols) claw(...) fang(...) eye(...) mouth_hole(...) base(c) (the white stone foot) cracks(...)
           strokes(...) (fur/rock texture) spots(...) branches(...)
Motion     blink_at(t, seed) twitch(t, seed)
Effects    claw_marks(c, x, y, s, a)   three glowing slashes (used by the board engine for every power hit)
Build      monster_api(FUNCS, TOPS) -> draw, sprite, EYES   (see monsters.py for how a monster module uses it)
Colours    INKB (outline ink), IVORY (white stone), BLACK (charcoal stone), GOLD, MOUTH, CLAW, TALON, CRACK, LW (outline width)
           AMB / AMB_L / AMB_D = the glow colour of eye() and claw_marks(): a monster module may set artkit.AMB = ... once.
           IRIS[style] = 4 iris colours for eye(style=...); a monster module may add its own style."""
import math, random
import skia
from fx import *

INKB = 0xFF17101C
IVORY = [0xFFFFFEF7, 0xFFF3EBD6, 0xFFC7B699]          # cream stone: our (white) side
BONE = IVORY
BLACK = [0xFF5B5366, 0xFF2B2433, 0xFF17121D]           # charcoal stone: Stockfish's (black) side
AMB, AMB_L, AMB_D = 0xFFFFB020, 0xFFFFE6A0, 0xFFB86A00  # glow accent of eyes and claw marks
LW = 15.
GOLD = [0xFFFFF4B4, 0xFFF0C43A, 0xFFA8720E]
MOUTH = [0xFFFF9AAE, 0xFFD0365A, 0xFF4A0A1C]
CLAW = [0xFFFFFFFF, 0xFFF1E9D6, 0xFFB3A48A]
TALON = [0xFF6A6470, 0xFF2E2A34, 0xFF141118]
CRACK = 0xFF9A8A70
SPOT = 0xFF2B1B14

# ---------------------------------------------------------------- tools
def smooth(pts, closed=True, k=1.):
    """a smooth curve through the points"""
    n = len(pts)
    g = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    p = skia.Path()
    p.moveTo(*pts[0][:2])
    for i in range(n if closed else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        p.cubicTo(b[0] + (c[0] - a[0]) / 6 * k, b[1] + (c[1] - a[1]) / 6 * k, c[0] - (d[0] - b[0]) / 6 * k, c[1] - (d[1] - b[1]) / 6 * k, c[0], c[1])
    if closed: p.close()
    return p


def poly(pts, closed=True):
    p = skia.Path()
    p.addPoly([skia.Point(*q[:2]) for q in pts], closed)
    return p


def lin(p0, p1, cols, pos=None):
    g = skia.Paint(AntiAlias=True)
    g.setShader(skia.GradientShader.MakeLinear([p0, p1], cols, pos))
    return g


def rad(x, y, r, cols, pos=None):
    g = skia.Paint(AntiAlias=True)
    g.setShader(skia.GradientShader.MakeRadial((x, y), r, cols, pos))
    return g


def halo(c, x, y, r, a, col=AMB):
    """a soft glow without a (slow) blur"""
    c.drawCircle(x, y, r, rad(x, y, r, [alpha(col, a), alpha(col, a * .55), alpha(col, 0)], [0, .45, 1]))


def box(x, y, w, h, r):
    p = skia.Path()
    p.addRRect(rrect(x, y, w, h, r))
    return p


def lum(col): return ((col >> 16) & 255) * .3 + ((col >> 8) & 255) * .59 + (col & 255) * .11


def solid(c, path, cols=IVORY, lw=LW, shade=(-34, -8), shine=True, deco=None, grad=None, ink=INKB):
    """outline, gradient, (pattern), soft shadow side and a light edge"""
    b = path.getBounds()
    c.drawPath(path, paint(ink, lw * 2))
    p0, p1 = grad or ((b.left(), b.top()), (b.right(), b.bottom()))
    c.drawPath(path, lin(p0, p1, cols, [0, .55, 1] if len(cols) == 3 else None))
    c.save()
    c.clipPath(path, doAntiAlias=True)
    if deco: deco()
    q = skia.Path(path)
    q.offset(*shade)
    d = skia.Op(path, q, skia.PathOp.kDifference_PathOp)
    if d: c.drawPath(d, paint(0x2E1A0A2A))
    if shine:
        q = skia.Path(path)
        q.offset(9, 10)
        d = skia.Op(path, q, skia.PathOp.kDifference_PathOp)
        if d: c.drawPath(d, paint(0x8CFFFFFF if lum(cols[0]) > 225 else 0x40FFFFFF))
    c.restore()


def limb(c, pts, ws, cols=BLACK, lw=11., gloss=True):
    """a jointed leg/arm: tapering parts with round joints"""
    parts = []
    for (a, b), (w0, w1) in zip(zip(pts, pts[1:]), zip(ws, ws[1:])):
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        p = skia.Path()
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        wm = (w0 + w1) / 2 * 1.12
        p.moveTo(a[0] + nx * w0, a[1] + ny * w0)
        p.quadTo(m[0] + nx * wm, m[1] + ny * wm, b[0] + nx * w1, b[1] + ny * w1)
        p.lineTo(b[0] - nx * w1, b[1] - ny * w1)
        p.quadTo(m[0] - nx * wm, m[1] - ny * wm, a[0] - nx * w0, a[1] - ny * w0)
        p.close()
        for q, r in ((a, w0), (b, w1)):
            o = skia.Path()
            o.addCircle(q[0], q[1], r)
            p = skia.Op(p, o, skia.PathOp.kUnion_PathOp) or p
        parts.append((p, a, b, nx, ny, w0, w1))
    for p, *_ in parts: c.drawPath(p, paint(INKB, lw * 2))
    for p, a, b, nx, ny, w0, w1 in parts:
        bb = p.getBounds()
        c.drawPath(p, lin((bb.left(), bb.top()), (bb.right(), bb.bottom()), cols, [0, .5, 1]))
        if gloss:
            s = -1 if nx > 0 else 1
            c.drawLine(lerp(a[0], b[0], .15) + s * nx * w0 * .45, lerp(a[1], b[1], .15) + s * ny * w0 * .45,
                       lerp(a[0], b[0], .8) + s * nx * w1 * .45, lerp(a[1], b[1], .8) + s * ny * w1 * .45, paint(0x55FFFFFF, max(3, w1 * .3)))


def cracks(c, *lines):
    for l in lines: c.drawPath(smooth(l, False, 0.), paint(CRACK, 6))


def base(c, x0=225, x1=775, ring=None, cols=IVORY):
    """the stone foot of the chess piece"""
    if ring: solid(c, box(ring[0], ring[1], ring[2] - ring[0], 84, 30), cols)
    solid(c, box(x0, 964, x1 - x0, 96, 36), cols)


def mirrored(c, f):
    c.save()
    c.translate(1000, 0)
    c.scale(-1, 1)
    f()
    c.restore()


def blink_at(t, seed):
    """0..1: a quick blink about every 4 s (mammals, birds and crocs all blink)"""
    k = (t + seed * 1.37) % 3.9
    return max(0., 1 - abs(k - .09) / .09) if k < .18 else 0.


def twitch(t, seed):
    """-1..1: a quick ear / whisker twitch now and then"""
    k = (t * .9 + seed * 1.7) % 3.3
    return math.sin(k / .3 * math.pi) if k < .3 else 0.


def rot(pts, an, cx, cy):
    """points turned an degrees about (cx, cy)"""
    m = skia.Matrix()
    m.setRotate(an, cx, cy)
    out = []
    for q in pts:
        p = m.mapXY(q[0], q[1])
        out.append((p.x(), p.y()))
    return out


def moved(pts, dx, dy): return [(x + dx, y + dy) for x, y in pts]


def oval(x, y, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry))
    return p


def ellipse_pts(cx, cy, rx, ry, n=16, a0=0.):
    return [(cx + rx * math.cos(a0 + i * math.tau / n), cy + ry * math.sin(a0 + i * math.tau / n)) for i in range(n)]


# ---------------------------------------------------------------- bodies, fur and feathers
def curve(pts, n=8):
    """dense Catmull-Rom samples (x, y, w) through control points (x, y, w)"""
    N = len(pts)
    out = []
    for i in range(N - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, N - 1)]
        for j in range(n):
            s = j / n
            s2, s3 = s * s, s * s * s
            out.append(tuple(.5 * (2 * p1[k] + (p2[k] - p0[k]) * s + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * s2
                                   + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * s3) for k in (0, 1, 2)))
    out.append(tuple(pts[-1][:3]))
    return out


def tube(P, caps=(True, True)):
    """dense (x, y, half-width) points -> outline path, samples (x, y, tx, ty, nx, ny, w, s)"""
    n = len(P)
    S = []
    s = 0.
    for i in range(n):
        x, y, w = P[i]
        a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1
        tx, ty = tx / L, ty / L
        if i: s += math.hypot(x - P[i - 1][0], y - P[i - 1][1])
        S.append((x, y, tx, ty, -ty, tx, max(w, .5), s))
    p = skia.Path()
    x, y, tx, ty, nx, ny, w, _ = S[0]
    p.moveTo(x + nx * w, y + ny * w)
    for x, y, tx, ty, nx, ny, w, _ in S[1:]: p.lineTo(x + nx * w, y + ny * w)
    if caps[1]:
        x, y, tx, ty, nx, ny, w, _ = S[-1]
        p.arcTo(skia.Rect.MakeLTRB(x - w, y - w, x + w, y + w), math.degrees(math.atan2(ny, nx)), -180, False)
    for x, y, tx, ty, nx, ny, w, _ in reversed(S): p.lineTo(x - nx * w, y - ny * w)
    if caps[0]:
        x, y, tx, ty, nx, ny, w, _ = S[0]
        p.arcTo(skia.Rect.MakeLTRB(x - w, y - w, x + w, y + w), math.degrees(math.atan2(-ny, -nx)), -180, False)
    p.close()
    return p, S


def at(S, s):
    """the sample at arc length s"""
    if s <= 0: return S[0]
    for i in range(1, len(S)):
        if S[i][7] >= s:
            a, b = S[i - 1], S[i]
            k = (s - a[7]) / ((b[7] - a[7]) or 1)
            return tuple(lerp(a[j], b[j], k) for j in range(8))
    return S[-1]


def edge(S):
    """the outline points of a tube (one side out, the other back)"""
    return [(q[0] + q[4] * q[6], q[1] + q[5] * q[6]) for q in S] + [(q[0] - q[4] * q[6], q[1] - q[5] * q[6]) for q in reversed(S)]


def closed_curve(pts, n=8):
    N = len(pts)
    out = []
    for i in range(N):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % N], pts[(i + 2) % N]
        for j in range(n):
            s = j / n
            s2, s3 = s * s, s * s * s
            out.append(tuple(.5 * (2 * p1[k] + (p2[k] - p0[k]) * s + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * s2
                                   + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * s3) for k in (0, 1)))
    return out


def resample(P, m):
    """m points evenly spaced along the closed polyline P"""
    Q = list(P) + [P[0]]
    d = [0.]
    for p, q in zip(Q, Q[1:]): d.append(d[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    L = d[-1]
    out, j = [], 0
    for i in range(m):
        s = L * i / m
        while j < len(d) - 2 and d[j + 1] < s: j += 1
        k = (s - d[j]) / ((d[j + 1] - d[j]) or 1)
        out.append((lerp(Q[j][0], Q[j + 1][0], k), lerp(Q[j][1], Q[j + 1][1], k)))
    return out


def shag(pts, n, amp, flow=(0., .35), seed=1, jit=.3, dense=False):
    """a furry closed outline through pts with n pointed tufts; amp = tuft length (or amp(x, y)), flow = which way the fur falls"""
    P = resample(pts if dense else closed_curve(pts), n)
    ar = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(n))
    sg = 1 if ar > 0 else -1
    r = random.Random(seed)
    p = skia.Path()
    p.moveTo(*P[0])
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1
        tx, ty = tx / L, ty / L
        nx, ny = ty * sg, -tx * sg
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        h = (amp(mx, my) if callable(amp) else amp) * (1 + r.uniform(-jit, jit))
        tip = (mx + nx * h + flow[0] * h, my + ny * h + flow[1] * h)
        p.quadTo(a[0] + nx * h * .8 + tx * L * .15, a[1] + ny * h * .8 + ty * L * .15, *tip)
        p.quadTo(mx + nx * h * .2 + tx * L * .3, my + ny * h * .2 + ty * L * .3, *b)
    p.close()
    return p


def strokes(c, x0, y0, x1, y1, n, ln=16, seed=1, ang=100, light=0x40FFFFFF, dark=0x2A000000, wd=4):
    """little fur strokes (drawn clipped inside a body)"""
    r = random.Random(seed)
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        c.drawLine(x, y, x + ux * ln, y + uy * ln, paint(light, wd))
        c.drawLine(x + 7, y + 3, x + 7 + ux * ln * .8, y + 3 + uy * ln * .8, paint(dark, wd))


def spots(c, x0, y0, x1, y1, step, r0, r1, seed, skip=None, col=SPOT):
    """solid spots (leopard / lizard / dalmatian pattern)"""
    rnd = random.Random(seed)
    y, row = y0, 0
    while y < y1:
        x = x0 + (step / 2 if row % 2 else 0)
        while x < x1:
            px, py = x + rnd.uniform(-.28, .28) * step, y + rnd.uniform(-.28, .28) * step
            r = rnd.uniform(r0, r1)
            an = rnd.uniform(0, 180)
            if not (skip and skip(px, py)):
                c.save()
                c.translate(px, py)
                c.rotate(an)
                c.drawOval(skia.Rect.MakeLTRB(-r * 1.15, -r * .85, r * 1.15, r * .85), paint(col))
                c.restore()
            x += step
        y += step * .87
        row += 1


def branches(c, segs, cols, lw=10., gloss=True):
    """several tubes (toes, fingers) that share one outline pass: segs = lists of (x, y, w)"""
    ps = [tube(curve(s, 6)) for s in segs]
    for p, S in ps: c.drawPath(p, paint(INKB, lw * 2))
    for p, S in ps:
        b = p.getBounds()
        c.drawPath(p, lin((b.left(), b.top()), (b.right(), b.bottom()), cols, [0, .5, 1]))
        if gloss:
            q0, q1 = S[1], S[-3]
            c.drawLine(q0[0] - q0[4] * q0[6] * .4, q0[1] - q0[5] * q0[6] * .4, q1[0] - q1[4] * q1[6] * .4, q1[1] - q1[5] * q1[6] * .4,
                       paint(0x66FFFFFF, max(2.5, q0[6] * .3)))
    return ps


def claw(c, x, y, ang, ln, wd, cols=CLAW, curl=.25, lw=8.):
    """a curved claw growing from (x, y) towards ang (degrees); curl > 0 bends it clockwise"""
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    nx, ny = -uy, ux
    K = (x + ux * ln * .62, y + uy * ln * .62)
    T = (x + ux * ln + nx * ln * curl, y + uy * ln + ny * ln * curl)
    p = skia.Path()
    p.moveTo(x - nx * wd, y - ny * wd)
    p.quadTo(K[0] - nx * wd * .75, K[1] - ny * wd * .75, *T)
    p.quadTo(K[0] + nx * wd * .55, K[1] + ny * wd * .55, x + nx * wd, y + ny * wd)
    p.close()
    c.drawPath(p, paint(INKB, lw * 2))
    c.drawPath(p, lin((x, y), T, cols, [0, .55, 1] if len(cols) == 3 else None))
    c.drawLine(x - nx * wd * .35 + ux * ln * .1, y - ny * wd * .35 + uy * ln * .1, K[0] - nx * wd * .25, K[1] - ny * wd * .25,
               paint(0x99FFFFFF, max(2., wd * .3)))


def fang(c, x, y, ln, lean=0., wd=17.):
    """a curved fang hanging down from (x, y) (negative ln: pointing up)"""
    if abs(ln) < 5: return
    c.save()
    c.translate(x, y)
    if ln < 0:
        c.scale(1, -1)
        ln = -ln
    p = skia.Path()
    p.moveTo(-wd, -10)
    p.quadTo(-wd * .9, ln * .55, lean, ln)
    p.quadTo(wd * .7, ln * .5, wd, -10)
    p.close()
    c.drawPath(p, paint(INKB, 14))
    c.drawPath(p, lin((-wd, 0), (wd, ln), [0xFFFFFFFF, 0xFFF3EEE2, 0xFFB9AE9A]))
    c.drawLine(-wd * .45, 0, -wd * .2 + lean * .5, ln * .6, paint(0xCCFFFFFF, max(2., wd * .22)))
    c.restore()


def tuft(b, d, ln, wd, bend=0.):
    """a pointed lock of fur / feather from base b in unit direction d"""
    nx, ny = -d[1], d[0]
    return smooth([(b[0] - nx * wd, b[1] - ny * wd), (b[0] + d[0] * ln * .5 - nx * wd * .75 + nx * bend, b[1] + d[1] * ln * .5 - ny * wd * .75 + ny * bend),
                   (b[0] + d[0] * ln + nx * bend * 1.6, b[1] + d[1] * ln + ny * bend * 1.6),
                   (b[0] + d[0] * ln * .45 + nx * wd * .6 + nx * bend, b[1] + d[1] * ln * .45 + ny * wd * .6 + ny * bend),
                   (b[0] + nx * wd, b[1] + ny * wd)], True, .7)


def feather(p, ang, ln, wd):
    """one long flight feather from p towards ang (degrees)"""
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    nx, ny = -uy, ux
    x, y = p
    return smooth([(x + nx * wd * .55, y + ny * wd * .55), (x + ux * ln * .45 + nx * wd, y + uy * ln * .45 + ny * wd),
                   (x + ux * ln * .84 + nx * wd * .78, y + uy * ln * .84 + ny * wd * .78), (x + ux * ln, y + uy * ln),
                   (x + ux * ln * .84 - nx * wd * .7, y + uy * ln * .84 - ny * wd * .7), (x + ux * ln * .45 - nx * wd, y + uy * ln * .45 - ny * wd),
                   (x - nx * wd * .55, y - ny * wd * .55), (x - ux * wd * .4, y - uy * wd * .4)], True, .85)


# ---------------------------------------------------------------- faces
_rec = None       # when a list: eye() records where it draws (for EYES)
IRIS = {None: [0xFFFFF7CF, 0xFFFFC43C, 0xFFF0880E, 0xFF8A3E06], 'slit': [0xFFFFF7CF, 0xFFFFC43C, 0xFFF0880E, 0xFF8A3E06],
        'red': [0xFFFFE8CC, 0xFFFF8A3A, 0xFFE0301A, 0xFF780C0A]}


def eye(c, x, y, r, look=(0, 0), lid=0., tilt=1, glow=1., blink=0., style=None, brow=None):
    """a glowing amber eye with a round pupil. lid 0..1 = how heavy / angry the brow is (tilt 1 = brow lower towards the right),
    blink 0..1 closes it. style 'slit' = a reptile slit pupil, 'red' = a big glowing red eye"""
    if _rec is not None:
        m = c.getTotalMatrix()
        p = m.mapXY(x, y)
        _rec.append((round(p.x()), round(p.y()), round(r * math.hypot(m.getScaleX(), m.getSkewY()))))
    red = style == 'red'
    halo(c, x, y, r * 1.8, min(1, .6 * glow), 0xFFFF4A1A if red else AMB)
    c.drawCircle(x, y, r + LW * .9, paint(INKB))
    c.drawCircle(x, y, r, rad(x - r * .15, y - r * .2, r * 1.2, IRIS.get(style, IRIS[None]), [0, .34, .72, 1]))
    c.save()
    q = skia.Path()
    q.addCircle(x, y, r)
    c.clipPath(q, doAntiAlias=True)
    px, py = x + look[0] * r * .3, y + look[1] * r * .3
    if style == 'slit':
        s = skia.Path()
        s.moveTo(px, py - r * .84)
        s.quadTo(px + r * .3, py, px, py + r * .84)
        s.quadTo(px - r * .3, py, px, py - r * .84)
        s.close()
        c.drawPath(s, paint(INKB))
    else:
        c.drawCircle(px, py, r * (.52 if red else .42), paint(INKB))
    c.drawCircle(x - r * .36, y - r * .38, r * (.24 if red else .2), paint(0xFFFFFFFF))
    c.drawCircle(x + r * .34, y + r * .4, r * .11, paint(0xB0FFFFFF))
    if lid or blink:
        lo, hi = y - r * (1.05 - .95 * lid), y - r * (1.05 - .1 * lid)
        lo, hi = lerp(lo, y + r * 1.1, blink), lerp(hi, y + r * 1.1, blink)
        a, b = (hi, lo) if tilt > 0 else (lo, hi)
        p = skia.Path()
        p.addPoly([skia.Point(x - r * 1.2, y - r * 1.4), skia.Point(x + r * 1.2, y - r * 1.4), skia.Point(x + r * 1.2, b), skia.Point(x - r * 1.2, a)], True)
        bc = brow or [0xFFF6EEDA, 0xFFC4B294]
        c.drawPath(p, lin((0, y - r), (0, y), bc))
        c.drawLine(x - r * 1.2, a, x + r * 1.2, b, paint(INKB, r * .2))
    c.restore()


def mouth_hole(c, pts, y0, y1):
    """an open mouth: dark red inside"""
    m = smooth(pts, True, .8)
    c.drawPath(m, paint(INKB, LW * 2))
    c.drawPath(m, lin((0, y0), (0, y1), [MOUTH[2], MOUTH[1], MOUTH[0]]))
    return m


def claw_marks(c, x, y, s, a=1.):
    """three big glowing slash marks (a grizzly swipe) centred at (x, y), each about s long"""
    if a <= 0: return
    if a < 1: c.saveLayerAlpha(None, int(255 * clamp(a)))
    for k in (-1, 0, 1):
        ox, oy = k * s * .26, -k * s * .05
        x0, y0 = x + ox - s * .34, y + oy - s * .5
        x1, y1 = x + ox + s * .3, y + oy + s * .48
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -uy, ux
        mx, my = (x0 + x1) / 2 + nx * s * .07, (y0 + y1) / 2 + ny * s * .07
        wd = s * .065 * (1 - .12 * abs(k))
        p = skia.Path()
        p.moveTo(x0, y0)
        p.quadTo(mx + nx * wd * 2, my + ny * wd * 2, x1, y1)
        p.quadTo(mx - nx * wd * 2, my - ny * wd * 2, x0, y0)
        p.close()
        for j in range(5):
            u = (j + .5) / 5
            halo(c, lerp(x0, x1, u) + nx * s * .05, lerp(y0, y1, u) + ny * s * .05, s * .2, .45)
        c.drawPath(p, paint(INKB, max(3., s * .04)))
        c.drawPath(p, lin((x0, y0), (x1, y1), [AMB_D, AMB, AMB_L, AMB, AMB_D], [0, .25, .5, .75, 1]))
        c.drawPath(smooth([(lerp(x0, x1, .15) + nx * s * .025, lerp(y0, y1, .15) + ny * s * .025), (mx, my), (lerp(x0, x1, .85) + nx * s * .025, lerp(y0, y1, .85) + ny * s * .025)], False),
                   paint(0xEEFFFFFF, max(2., s * .022)))
    if a < 1: c.restore()


# ---------------------------------------------------------------- building a monster module
def monster_api(FUNCS, TOPS):
    """FUNCS: {kind: f(c, t, act)} drawing in the 1000 x 1100 box; TOPS: {kind: highest drawn y at rest}.
    Returns draw, sprite, EYES with the interface the engine expects."""
    def draw(c, kind, x, yb, h, t, act=0., flip=False):
        k = h / (1060 - TOPS[kind])
        c.save()
        c.translate(x, yb)
        c.scale(-k if flip else k, k)
        c.translate(-500, -1060)
        FUNCS[kind](c, t, act)
        c.restore()

    cache = {}

    def sprite(kind, t, act=0., px=300, steps=12, period=1.6):
        n = int(t / period * steps) % steps
        q = 0 if act < .12 else 1 if act < .6 else 2
        key = (kind, n, q, px)
        if key not in cache:
            s = skia.Surface(int(px * 1.5), int(px * 1.12))
            sc = s.getCanvas()
            sc.clear(0)
            draw(sc, kind, px * .75, px * 1.1, px, n / steps * period * 1.963, (0, .5, 1)[q])
            cache[key] = s.makeImageSnapshot().withDefaultMipmaps()
        return cache[key]

    return draw, sprite, record_eyes(FUNCS)


def record_eyes(FUNCS):
    """{kind: [(x, y, r), ...]} where eye() draws each eye at rest (box coordinates), for glowing eyes in the dark"""
    global _rec
    out = {}
    s = skia.Surface(4, 4)
    for k, f in FUNCS.items():
        _rec = []
        try: f(s.getCanvas(), 0., 0.)
        finally:
            out[k] = _rec
            _rec = None
    return out


def test_sheet(draw, kinds, path):
    """kinds at rest (top row) and in action (bottom row) on board squares -> path (png)"""
    S = skia.Surface(500 * len(kinds), 1120)
    cv = S.getCanvas()
    cv.clear(0xFF000000)
    for j in range(2):
        for i, k in enumerate(kinds):
            cv.drawRect(skia.Rect.MakeXYWH(i * 500, j * 560, 500, 560), paint(0xFFECEBD2 if (i + j) % 2 else 0xFF6E9560))
            draw(cv, k, i * 500 + 250, j * 560 + 540, 500, .7 + j * .35, j)
    S.makeImageSnapshot().save(path)
