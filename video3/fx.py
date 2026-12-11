"""Drawing helpers shared by every scene: colours, easing, text (pop_text, label, stamp), goo bands and wipes, explosions,
shattering pieces, arrows, glow, film grain. Paths are relative to this folder, so it works from any working directory."""
import os, skia, math, random, cv2, numpy as np
from pieces import piece_image

W, H = 1920, 1080
INK = 0xFF140A1C
VIO, VIO_L, VIO_D, GRN, RED, GOLD, WHITE, CYAN = (0xFFFFA62B, 0xFFFFE2A8, 0xFFB86A00, 0xFF62F0A0, 0xFFFF4A5A, 0xFFFFC93C,
                                                0xFFFFFFFF, 0xFF7FE3FF)
HERE = os.path.dirname(os.path.abspath(__file__))
GOO = [0xFF8A4A08, 0xFFE89A1A, 0xFFFFD060]       # goo of the wipes / top band (dark, mid, light); render.py sets it from theme.py
TF = {k: skia.Typeface.MakeFromFile(os.path.join(HERE, 'fonts', v)) for k, v in dict(
    title='LuckiestGuy-Regular.ttf', black='Montserrat-Black.ttf', bold='Montserrat-Bold.ttf', mono='ShareTechMono-400.ttf').items()}
SMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())


def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, t): return a + (b - a) * t
def eout(t): t = clamp(t); return 1 - (1 - t) ** 3
def eio(t): t = clamp(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def back(t, s=1.9): t = clamp(t) - 1; return 1 + t * t * ((s + 1) * t + s)


def alpha(col, a):
    return (int(clamp(a) * ((col >> 24) & 255)) << 24) | (col & 0xFFFFFF)


def mix(c1, c2, t):
    r = 0
    for sh in (24, 16, 8, 0):
        r |= int(lerp((c1 >> sh) & 255, (c2 >> sh) & 255, clamp(t))) << sh
    return r


def paint(col, stroke=0, blur=0, cap=True):
    p = skia.Paint(AntiAlias=True, Color=col)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def rrect(x, y, w, h, r): return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)


_img = {}


def art(name, maxh=900):
    """character cut-out as a premultiplied skia image with mipmaps"""
    k = (name, maxh)
    if k not in _img:
        a = cv2.imread(name if name.endswith('.png') else os.path.join(HERE, 'art', 'cut', name + '.png'), cv2.IMREAD_UNCHANGED)
        if a.shape[0] > maxh:
            s = maxh / a.shape[0]
            f = a.astype(np.float32)
            f[..., :3] *= f[..., 3:] / 255
            f = cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            al = np.maximum(f[..., 3:], 1) / 255
            f[..., :3] /= al
            a = f.clip(0, 255).astype(np.uint8)
        im = skia.Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA).copy(), colorType=skia.kRGBA_8888_ColorType)
        _img[k] = im.withDefaultMipmaps()
    return _img[k]


def std(sym):
    k = ('std', sym)
    if k not in _img: _img[k] = piece_image(sym).withDefaultMipmaps()
    return _img[k]


# ---------------------------------------------------------------- text
def text_w(t, size, face='title'): return skia.Font(TF[face], size).measureText(t)


def label(c, t, x, y, size, col=WHITE, face='black', align='l'):
    f = skia.Font(TF[face], size)
    f.setSubpixel(True)
    w = f.measureText(t)
    x -= {'l': 0, 'c': w / 2, 'r': w}[align]
    c.drawString(t, x, y, f, paint(col))
    return w


def text_path(t, size, face='title', drips=0, seed=1, grow=1.0):
    f = skia.Font(TF[face], size)
    gl = f.textToGlyphs(t)
    ws = f.getWidths(gl)
    out = skia.Path()
    x = 0
    for g, w in zip(gl, ws):
        p = f.getPath(g)
        if p is not None:
            q = skia.Path(p)
            q.offset(x, 0)
            out.addPath(q)
        x += w
    if drips:
        rnd = random.Random(seed)
        xs = [k for k in range(int(size * .1), int(x), max(3, int(size * .05))) if out.contains(k, -size * .04)]
        rnd.shuffle(xs)
        used = []
        for k in xs:
            if all(abs(k - u) > size * .2 for u in used) and len(used) < drips:
                used.append(k)
                ln = size * rnd.uniform(.1, .46) * grow
                wd = size * rnd.uniform(.035, .06)
                d = skia.Path()
                d.addRoundRect(skia.Rect.MakeLTRB(k - wd, -size * .08, k + wd, ln), wd, wd)
                d.addCircle(k, ln - wd * .3, wd * 1.35 if grow > .4 else wd)
                out = skia.Op(out, d, skia.PathOp.kUnion_PathOp)
    return out, x


def pop_text(c, t, x, y, size, col=WHITE, age=1., left=1., rot=-2., glow=True, align='c', drips=0, seed=3, dark=INK):
    """big cartoon word: pops in with overshoot, fades out in the last 0.18 s"""
    if age < 0 or left < 0: return
    s = lerp(.35, 1, back(age / .22, 2.6)) * (1 + .012 * math.sin(age * 5))
    a = clamp(age / .07) * clamp(left / .18)
    path, w = text_path(t, size, drips=drips, seed=seed, grow=eout((age - .15) / .9))
    c.save()
    c.translate(x, y)
    c.rotate(rot * (1 + .25 * math.sin(age * 3)))
    c.scale(s, s)
    c.translate({'c': -w / 2, 'l': 0, 'r': -w}[align], size * .36)
    if a < 1: c.saveLayerAlpha(None, int(a * 255))
    if glow: c.drawPath(path, paint(alpha(col, .75), size * .3, size * .2))
    c.drawPath(path, paint(dark, size * .27))
    p2 = skia.Path(path)
    p2.offset(0, size * .05)
    c.drawPath(p2, paint(dark, size * .27))
    f = paint(col)
    f.setShader(skia.GradientShader.MakeLinear([(0, -size * .72), (0, size * .12)], [mix(col, WHITE, .62), col, mix(col, 0xFF000000, .18)], [0, .55, 1]))
    c.drawPath(path, f)
    if a < 1: c.restore()
    c.restore()


def stamp(c, t, x, y, size, col, age, rot=-8, sub=None):
    if age < 0: return
    s = lerp(2.6, 1, eout(age / .16))
    a = clamp(age / .1)
    w = text_w(t, size)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    c.saveLayerAlpha(None, int(a * 255))
    R = rrect(-w / 2 - size * .35, -size * .72, w + size * .7, size * 1.32, size * .16)
    c.drawRRect(R, paint(0xCC12060C))
    c.drawRRect(R, paint(col, size * .09))
    label(c, t, 0, size * .3, size, col, 'title', 'c')
    if sub: label(c, sub, 0, size * .95, size * .22, WHITE, 'black', 'c')
    c.restore()
    c.restore()


# ---------------------------------------------------------------- goo
def blob(c, x, y, r, col=VIO, hl=True):
    c.drawCircle(x, y, r + max(2, r * .2), paint(INK))
    c.drawCircle(x, y, r, paint(col))
    if hl and r > 5: c.drawCircle(x - r * .33, y - r * .36, r * .26, paint(0xCCFFF6DD))


def splat_path(r, seed):
    rnd = random.Random(seed)
    n = 11
    p = skia.Path()
    p.addCircle(0, 0, r * .62)
    for i in range(n):
        a = i / n * math.tau + rnd.uniform(-.2, .2)
        d = r * rnd.uniform(.5, .98)
        q = skia.Path()
        rr = r * rnd.uniform(.1, .2)
        q.addCircle(math.cos(a) * d, math.sin(a) * d * .8, rr)
        e = skia.Path()
        ca, sa = math.cos(a), math.sin(a) * .8
        e.moveTo(-sa * rr * .8, ca * rr * .8)
        e.lineTo(ca * d - sa * rr * .5, sa * d + ca * rr * .5)
        e.lineTo(ca * d + sa * rr * .5, sa * d - ca * rr * .5)
        e.lineTo(sa * rr * .8, -ca * rr * .8)
        e.close()
        p = skia.Op(skia.Op(p, q, skia.PathOp.kUnion_PathOp), e, skia.PathOp.kUnion_PathOp)
    return p


_sp = {}


def splat(c, x, y, r, age, seed, hold=4.2):
    if age < 0 or age > hold + 1: return
    k = (round(r), seed)
    if k not in _sp: _sp[k] = splat_path(r, seed)
    a = .88 * clamp((hold + 1 - age) / 1.)
    s = back(age / .2, 1.5)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawPath(_sp[k], paint(alpha(0xFF4A2A06, a), r * .1))
    c.drawPath(_sp[k], paint(alpha(0xFFE89A1A, a)))
    c.save()
    c.scale(.62, .5)
    c.translate(-r * .1, -r * .22)
    c.drawPath(_sp[k], paint(alpha(0xFFFFD060, a * .65)))
    c.restore()
    c.restore()


def star_path(n, r1, r2, rnd):
    p = skia.Path()
    for i in range(n * 2):
        a = i / (n * 2) * math.tau
        r = (r1 if i % 2 == 0 else r2) * rnd.uniform(.82, 1.12)
        (p.moveTo if i == 0 else p.lineTo)(math.cos(a) * r, math.sin(a) * r)
    p.close()
    return p


def boom(c, x, y, sq, age, seed, power=1.):
    """goo explosion on a square of size sq"""
    if age < 0 or age > 1.5: return
    rnd = random.Random(seed)
    R = sq * 1.55 * power
    if age < .3:
        a = 1 - age / .3
        g = skia.Paint(AntiAlias=True)
        rr = R * lerp(1.1, 1.9, eout(age / .3))
        g.setShader(skia.GradientShader.MakeRadial((x, y), rr, [alpha(0xFFFFFFFF, a), alpha(0xFFE2A6FF, a * .9), alpha(VIO, a * .5), 0x00A020FF], [0, .25, .6, 1]))
        c.drawCircle(x, y, rr, g)
    if age < .24:
        s = lerp(.35, 1.12, eout(age / .12)) * (1 if age < .14 else lerp(1, .8, (age - .14) / .1))
        al = 1 if age < .14 else 1 - (age - .14) / .1
        c.save()
        c.translate(x, y)
        c.rotate(rnd.uniform(0, 40))
        c.scale(s, s)
        st = star_path(13, R * 1.02, R * .6, random.Random(seed + 1))
        c.drawPath(st, paint(alpha(INK, al), sq * .09))
        c.drawPath(st, paint(alpha(0xFFB44BFF, al)))
        c.scale(.66, .66)
        c.drawPath(st, paint(alpha(0xFFF3C9FF, al)))
        c.scale(.55, .55)
        c.drawPath(st, paint(alpha(0xFFFFFFFF, al)))
        c.restore()
    if age < .6:
        k = eout(age / .6)
        c.drawCircle(x, y, R * (0.4 + 1.25 * k), paint(alpha(0xFFE9B8FF, (1 - k) * .95), max(1., sq * .17 * (1 - k))))
        c.drawCircle(x, y, R * (0.2 + .95 * k), paint(alpha(VIO, (1 - k) * .7), max(1., sq * .08 * (1 - k))))
    for i in range(30):
        an = rnd.uniform(0, math.tau)
        sp = sq * rnd.uniform(2.2, 7.6) * power
        life = rnd.uniform(.5, 1.25)
        r0 = sq * rnd.uniform(.035, .125)
        drag = (1 - math.exp(-3.2 * age)) / 3.2
        if age > life: continue
        px = x + math.cos(an) * sp * drag
        py = y + math.sin(an) * sp * .85 * drag - sq * 1.2 * age + sq * 5.2 * age * age
        k = 1 - (age / life) ** 3
        blob(c, px, py, r0 * k, VIO if i % 3 else 0xFFC46BFF)


def shatter(c, img, x, y, w, h, cx, cy, age, seed):
    """break a piece picture (top-left x,y size w,h) into shards flying away from (cx,cy)"""
    if age < 0 or age > 1.1: return
    rnd = random.Random(seed)
    n = 4
    g = [[(x + w * (i / n + (rnd.uniform(-.08, .08) if 0 < i < n else 0)), y + h * (j / n + (rnd.uniform(-.07, .07) if 0 < j < n else 0)))
          for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n):
            a, b, d, e = g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]
            for tri in ((a, b, d), (a, d, e)):
                mx = sum(p[0] for p in tri) / 3
                my = sum(p[1] for p in tri) / 3
                dx, dy = mx - cx, my - cy
                L = math.hypot(dx, dy) + 1
                sp = w * rnd.uniform(2.2, 5.5)
                dr = (1 - math.exp(-2.6 * age)) / 2.6
                ox = (dx / L + rnd.uniform(-.5, .5)) * sp * dr
                oy = (dy / L + rnd.uniform(-.8, .25)) * sp * dr + w * 5.6 * age * age - w * .7 * age
                c.save()
                c.translate(mx + ox, my + oy)
                c.rotate(rnd.uniform(-560, 560) * age)
                k = clamp((1.1 - age) / .35)
                c.scale(k, k)
                c.translate(-mx, -my)
                p = skia.Path()
                p.moveTo(*tri[0])
                p.lineTo(*tri[1])
                p.lineTo(*tri[2])
                p.close()
                c.clipPath(p, doAntiAlias=True)
                c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, w, h), SMP)
                c.restore()


def drip_edge(y, t, seed, amp=60, n=15, down=True):
    """a goo edge across the screen with hanging drips; returns list of points left to right"""
    rnd = random.Random(seed)
    segs = []
    x = -80.
    while x < W + 120:
        w = rnd.uniform(70, 170)
        ln = rnd.uniform(.15, 1.) ** 1.6 * amp * (1 + .12 * math.sin(t * rnd.uniform(.6, 1.6) + rnd.uniform(0, 6)))
        segs.append((x, w, ln))
        x += w
    return segs


def goo_band(c, y0, y1, t, seed=5, amp=120):
    """goo sheet between y0 (top edge) and y1 (bottom edge, with drips)"""
    p = skia.Path()
    top = drip_edge(y0, t, seed + 9, amp * .8)
    bot = drip_edge(y1, t, seed, amp)
    p.moveTo(-90, y0)
    for (x, w, ln) in top:
        p.cubicTo(x + w * .3, y0, x + w * .3, y0 + ln, x + w * .5, y0 + ln)
        p.cubicTo(x + w * .7, y0 + ln, x + w * .7, y0, x + w, y0)
    p.lineTo(W + 200, y1)
    for (x, w, ln) in reversed(bot):
        p.cubicTo(x + w * .72, y1, x + w * .7, y1 + ln, x + w * .5, y1 + ln)
        p.cubicTo(x + w * .3, y1 + ln, x + w * .28, y1, x, y1)
    p.close()
    c.drawPath(p, paint(INK, 22))
    f = skia.Paint(AntiAlias=True)
    f.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y1 + amp)], list(GOO), [0, .6, 1]))
    c.drawPath(p, f)
    for (x, w, ln) in bot:
        if ln > amp * .3:
            c.drawRoundRect(skia.Rect.MakeXYWH(x + w * .4, y1 + ln * .25, w * .07, ln * .5), 5, 5, paint(0xAAFFF3D6))


def slime_wipe(c, t, tc, dur=.84):
    """covers the screen exactly at tc, then uncovers it"""
    p = (t - tc) / dur + .5
    if p <= 0 or p >= 1: return
    y1 = lerp(-260, H + 60, eio(clamp(p / .5)))
    y0 = lerp(-420, H + 140, eio(clamp((p - .5) / .5)))
    goo_band(c, y0, y1, t * 2, seed=int(tc * 7) % 97, amp=190)


_noise = None


def post(c, t, vig=.55, grain=.05):
    global _noise
    g = skia.Paint(AntiAlias=True)
    g.setShader(skia.GradientShader.MakeRadial((W / 2, H / 2), W * .63, [0, 0, alpha(0xFF000000, vig)], [0, .55, 1]))
    c.drawRect(skia.Rect.MakeWH(W, H), g)
    if _noise is None:
        r = np.random.RandomState(3)
        n = r.randint(0, 256, (540, 960), np.uint8)
        a = np.dstack([n, n, n, np.full_like(n, int(255 * grain))]).copy()
        _noise = skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType)
    k = int(t * 30)
    c.save()
    c.translate(-(k * 137 % 400), -(k * 91 % 300))
    c.scale(2.6, 2.6)
    p = skia.Paint()
    p.setBlendMode(skia.BlendMode.kOverlay)
    c.drawImage(_noise, 0, 0, skia.SamplingOptions(), p)
    c.restore()


def arrow(c, x0, y0, x1, y1, col, grow=1., wd=16):
    if grow <= 0: return
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    Lg = L * eout(grow)
    hx, hy = x0 + ux * Lg, y0 + uy * Lg
    hl = min(wd * 2.5, Lg)
    bx, by = hx - ux * hl, hy - uy * hl
    p = skia.Path()
    q = wd / 2
    p.moveTo(x0 - uy * q, y0 + ux * q)
    p.lineTo(bx - uy * q, by + ux * q)
    p.lineTo(bx - uy * wd * 1.25, by + ux * wd * 1.25)
    p.lineTo(hx, hy)
    p.lineTo(bx + uy * wd * 1.25, by - ux * wd * 1.25)
    p.lineTo(bx + uy * q, by - ux * q)
    p.lineTo(x0 + uy * q, y0 - ux * q)
    p.close()
    c.drawPath(p, paint(INK, 9))
    c.drawPath(p, paint(col))


def glow_circle(c, x, y, r, col, a=1.):
    g = skia.Paint(AntiAlias=True)
    g.setShader(skia.GradientShader.MakeRadial((x, y), r, [alpha(col, a), alpha(col, a * .45), alpha(col, 0)], [0, .4, 1]))
    c.drawCircle(x, y, r, g)
