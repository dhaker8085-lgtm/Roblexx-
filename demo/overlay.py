"""2D motion-graphics layer: word captions, labels, cards, badges. Reads frames/f_####.png, writes comp/c_####.png.
python3 overlay.py [first last]"""
import json, math, os, sys, re
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, 'fonts')
A = json.load(open(os.path.join(HERE, 'anchors.json')))
FPS, NF, ANCH = A['fps'], A['nf'], A['anchors']
WORDS = json.load(open(os.path.join(HERE, 'words.json')))
W, H = 1080, 1920
os.makedirs(os.path.join(HERE, 'comp'), exist_ok=True)


@lru_cache(None)
def font(w, size):
    return ImageFont.truetype(os.path.join(FD, f'poppins-latin-{w}-normal.woff'), size)


def clamp(x, a=0, b=1):
    return max(a, min(b, x))


def out_back(x):
    x = clamp(x)
    c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


@lru_cache(None)
def text_img(text, w, size, fill, stroke, sw):
    f = font(w, size)
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    l, t, r, b = d.textbbox((0, 0), text, font=f, stroke_width=sw)
    im = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im


def place(base, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 1:
        im = im.copy()
        im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def env(t, t0, t1, pop=0.28, fade=0.18):
    """scale, alpha for an element visible t0..t1 with pop-in and fade-out"""
    if t < t0 or t > t1 + fade:
        return 0, 0
    s = out_back((t - t0) / pop)
    a = clamp((t - t0) / 0.08) * (1 - clamp((t - t1) / fade))
    return s, a


def anchor(f, k, dx=0, dy=0):
    x, y, _ = ANCH[str(f)][k]
    return x + dx, y + dy


def shadow_card(w, h, r=34, fill=(255, 255, 255, 255)):
    pad = 30
    im = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 10, pad + w, pad + h + 10], r, fill=(20, 30, 40, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad, pad + w, pad + h], r, fill=fill, outline=(30, 26, 26, 255), width=5)
    return im, d, pad


# ---------------------------------------------------------------- static graphics
@lru_cache(None)
def temp_card():
    im, d, p = shadow_card(470, 260)
    # thermometer icon
    x, y = p + 70, p + 40
    d.rounded_rectangle([x - 20, y, x + 20, y + 150], 20, fill=(255, 255, 255), outline=(30, 26, 26), width=5)
    d.ellipse([x - 38, y + 130, x + 38, y + 206], fill=(235, 72, 58), outline=(30, 26, 26), width=5)
    d.rounded_rectangle([x - 9, y + 40, x + 9, y + 150], 9, fill=(235, 72, 58))
    for i in range(4):
        d.line([x + 22, y + 30 + i * 28, x + 36, y + 30 + i * 28], fill=(30, 26, 26), width=4)
    t1 = text_img('95°F', 800, 118, (255, 196, 50), (30, 26, 26), 7)
    t2 = text_img('35°C', 700, 52, (110, 110, 110), (255, 255, 255), 0)
    im.alpha_composite(t1, (p + 150, p + 40))
    im.alpha_composite(t2, (p + 205, p + 175))
    return im


@lru_cache(None)
def check_badge():
    s = 150
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(22, 80), (60, 118), (128, 34)], fill=(30, 26, 26), width=34, joint='curve')
    d.line([(22, 80), (60, 118), (128, 34)], fill=(92, 205, 88), width=20, joint='curve')
    return im


def day_badge():
    im = Image.new('RGBA', (330, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for ox in (10, 46):
        d.polygon([(ox, 25), (ox + 36, 55), (ox, 85)], fill=(255, 196, 50), outline=(30, 26, 26), width=5)
    t = text_img('day 1', 800, 74, (255, 255, 255), (30, 26, 26), 7)
    im.alpha_composite(t, (100, 55 - t.height // 2))
    return im


DAY = day_badge()


def arrow(base, p0, p1, color, prog=1.0, width=16):
    d = ImageDraw.Draw(base)
    x0, y0 = p0
    x1, y1 = x0 + (p1[0] - x0) * prog, y0 + (p1[1] - y0) * prog
    ang = math.atan2(y1 - y0, x1 - x0)
    hl = 46
    bx, by = x1 - hl * math.cos(ang), y1 - hl * math.sin(ang)
    for wdt, col in ((width + 12, (30, 26, 26, 255)), (width, color)):
        d.line([(x0, y0), (bx, by)], fill=col, width=wdt)
    pts = [(x1, y1), (bx + 30 * math.cos(ang + math.pi / 2), by + 30 * math.sin(ang + math.pi / 2)),
           (bx - 30 * math.cos(ang + math.pi / 2), by - 30 * math.sin(ang + math.pi / 2))]
    d.polygon(pts, fill=color, outline=(30, 26, 26, 255), width=6)


def week_bar(base, t):
    t0 = 20.08
    s, a = env(t, t0, 30)
    if a <= 0:
        return
    im, d, p = shadow_card(900, 200, r=40)
    stops = [('week 1', '95°F'), ('week 2', '90°F'), ('week 3', '85°F')]
    xs = [p + 150, p + 450, p + 750]
    yb = p + 130
    d.rounded_rectangle([xs[0], yb - 9, xs[2], yb + 9], 9, fill=(225, 230, 234))
    prog = clamp((t - 20.6) / 3.0)
    xe = xs[0] + (xs[2] - xs[0]) * prog
    d.rounded_rectangle([xs[0], yb - 9, max(xs[0] + 18, xe), yb + 9], 9, fill=(255, 196, 50))
    for i, (wk, tp) in enumerate(stops):
        on = xe >= xs[i] - 2
        d.ellipse([xs[i] - 20, yb - 20, xs[i] + 20, yb + 20], fill=(255, 196, 50) if on else (255, 255, 255),
                  outline=(30, 26, 26), width=5)
        tl = text_img(wk, 600, 34, (120, 120, 120), (255, 255, 255), 0)
        tt = text_img(tp, 800, 60, (235, 90, 60) if on else (180, 180, 180), (30, 26, 26) if on else (255, 255, 255), 5 if on else 0)
        im.alpha_composite(tl, (xs[i] - tl.width // 2, p + 14))
        im.alpha_composite(tt, (xs[i] - tt.width // 2, p + 46))
    place(base, im, W / 2, 300, s, a)


# ---------------------------------------------------------------- per frame
def caption(base, t):
    cur = None
    for i, w in enumerate(WORDS):
        nxt = WORDS[i + 1]['s'] if i + 1 < len(WORDS) else w['e'] + 0.6
        if w['s'] - 0.03 <= t < min(nxt, w['e'] + 0.7):
            cur = w
    if not cur:
        return
    txt = re.sub(r"[^\w'’-]", '', cur['w']).lower()
    if txt in ('ninety',):
        txt = 'ninety'
    im = text_img(txt, 700, 92, (255, 255, 255), (24, 20, 20), 9)
    s = 1 + 0.12 * (1 - clamp((t - cur['s']) / 0.12))
    place(base, im, W / 2, 1290, s, 1)


def label(base, t, f, text, t0, t1, key, dx, dy, fill, stroke=(30, 26, 26), size=88):
    s, a = env(t, t0, t1)
    if a > 0:
        x, y = anchor(f, key, dx, dy)
        place(base, text_img(text, 800, size, fill, stroke, 8), x, y, s, a)


def frame(f):
    t = (f - 1) / FPS
    src = os.path.join(HERE, os.environ.get('SRC', 'frames'), f'f_{f:04d}.png')
    base = Image.open(src).convert('RGBA').resize((W, H), Image.LANCZOS)
    # day badge
    s, a = env(t, 2.83, 6.2)
    place(base, DAY, 230, 240, s, a)
    # brooder label
    label(base, t, f, 'brooder', 4.8, 7.3, 'box_top', 0, -40, (70, 214, 236))
    # 3 ft dimension line along the front edge
    s, a = env(t, 7.42, 8.55)
    if a > 0:
        p0, p1 = anchor(f, 'box_fl'), anchor(f, 'box_fr')
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        prog = clamp((t - 7.42) / 0.35)
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        q0 = (mx + (p0[0] - mx) * prog, my + (p0[1] - my) * prog - 40)
        q1 = (mx + (p1[0] - mx) * prog, my + (p1[1] - my) * prog - 40)
        for wdt, col in ((16, (30, 26, 26, 255)), (8, (255, 196, 50, 255))):
            d.line([q0, q1], fill=col, width=wdt)
            for q in (q0, q1):
                d.line([(q[0], q[1] - 26), (q[0], q[1] + 26)], fill=col, width=wdt)
        if a < 1:
            lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        base.alpha_composite(lay)
        place(base, text_img('3 ft', 800, 110, (255, 196, 50), (30, 26, 26), 8), mx, my - 230, s, a)
        place(base, text_img('90 cm', 700, 46, (255, 196, 50), (30, 26, 26), 5), mx, my - 162, s, a)
    # heat lamp
    label(base, t, f, 'heat lamp', 8.99, 10.9, 'lamp', 0, -150, (255, 86, 72), (255, 255, 255))
    # temperature card
    s, a = env(t, 11.08, 13.1)
    place(base, temp_card(), W / 2, 330, s, a)
    # warm / cool + arrow
    label(base, t, f, 'warm', 13.35, 15.8, 'glow', 0, -30, (255, 150, 60), size=80)
    label(base, t, f, 'cool', 13.85, 15.8, 'cool', 0, 70, (90, 170, 245), size=80)
    s, a = env(t, 14.09, 15.8)
    if a > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        g = anchor(f, 'glow', 80, 40)
        c = anchor(f, 'cool', -90, 10)
        arrow(lay, g, c, (255, 255, 255, 255), clamp((t - 14.09) / 0.4))
        if a < 1:
            lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        base.alpha_composite(lay)
    # pebbles + check
    label(base, t, f, 'pebbles', 17.29, 19.9, 'dish', 0, -230, (70, 214, 236))
    s, a = env(t, 19.31, 19.95)
    if a > 0:
        x, y = anchor(f, 'dish', 170, -60)
        place(base, check_badge(), x, y, s, a)
    # week bar + raise lamp arrow + -5°F badge
    week_bar(base, t)
    s, a = env(t, 21.12, 23.0)
    if a > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        x, y = anchor(f, 'lamp', 150, 60)
        bob = 10 * math.sin(t * 8)
        arrow(lay, (x, y + 90 + bob), (x, y - 70 + bob), (92, 205, 88, 255), 1.0, 18)
        if a < 1:
            lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        base.alpha_composite(lay)
    s, a = env(t, 23.2, 30)
    if a > 0:
        place(base, text_img('-5°F every week', 800, 76, (255, 255, 255), (235, 90, 60), 9), W / 2, 1480, s, a)
    caption(base, t)
    base.convert('RGB').save(os.path.join(HERE, 'comp', f'c_{f:04d}.png'), compress_level=1)


if __name__ == '__main__':
    a = sys.argv[1:]
    f0, f1 = (int(a[0]), int(a[1])) if a else (1, NF)
    for f in range(f0, f1 + 1):
        if os.path.exists(os.path.join(HERE, os.environ.get('SRC', 'frames'), f'f_{f:04d}.png')):
            frame(f)
