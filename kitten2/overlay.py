"""2D motion-graphics layer (reference style): captions, labels, badges, cards, poofs.
Reads frames/f_####.png + frames/a_####.json, writes comp/c_####.png.
python3 overlay.py [first last]"""
import json, math, os, sys, re
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, 'fonts')
FPS = float(os.environ.get('FPS', '24'))
SRC = os.path.join(HERE, os.environ.get('SRC', 'frames'))
OUT = os.path.join(HERE, os.environ.get('OUT', 'comp'))
WT = json.load(open(os.path.join(HERE, 'words_t.json')))
WORDS, DUR = WT['words'], WT['duration']
T = json.load(open(os.path.join(HERE, 'times.json')))
W, H = 1080, 1920
INK = (30, 26, 26)
YEL, RED, GRN, BLU, CYA, ORG, PNK = (255, 196, 50), (240, 74, 62), (92, 205, 88), (90, 170, 245), (70, 214, 236), (255, 150, 60), (255, 128, 170)
WHITE = (255, 255, 255)
os.makedirs(OUT, exist_ok=True)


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


def fade_img(im, alpha):
    if alpha >= 0.999:
        return im
    im = im.copy()
    im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    return im


def place(base, im, cx, cy, scale=1.0, alpha=1.0, keep_in=True):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    im = fade_img(im, alpha)
    if keep_in:
        cx = clamp(cx, im.width / 2 + 24, W - im.width / 2 - 24)
        cy = clamp(cy, im.height / 2 + 60, H - im.height / 2 - 60)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def env(t, t0, t1, pop=0.28, fade=0.18):
    if t < t0 or t > t1 + fade:
        return 0, 0
    s = out_back((t - t0) / pop)
    a = clamp((t - t0) / 0.08) * (1 - clamp((t - t1) / fade))
    return s, a


ANCH = {}


def anchor(k, dx=0, dy=0):
    x, y, _ = ANCH[k]
    return x + dx, y + dy


def shadow_card(w, h, r=34, fill=(255, 255, 255, 255)):
    pad = 30
    im = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 10, pad + w, pad + h + 10], r, fill=(20, 30, 40, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad, pad + w, pad + h], r, fill=fill, outline=INK, width=5)
    return im, d, pad


def arrow(base, p0, p1, color, prog=1.0, width=16, alpha=1.0):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0 = p0
    x1, y1 = x0 + (p1[0] - x0) * prog, y0 + (p1[1] - y0) * prog
    ang = math.atan2(y1 - y0, x1 - x0)
    bx, by = x1 - 46 * math.cos(ang), y1 - 46 * math.sin(ang)
    for wdt, col in ((width + 12, INK + (255,)), (width, color + (255,))):
        d.line([(x0, y0), (bx, by)], fill=col, width=wdt)
    n = (math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2))
    d.polygon([(x1, y1), (bx + 30 * n[0], by + 30 * n[1]), (bx - 30 * n[0], by - 30 * n[1])], fill=color + (255,), outline=INK + (255,), width=6)
    base.alpha_composite(fade_img(lay, alpha))


def poof(base, x, y, t, t0, size=1.0, dur=0.55):
    u = (t - t0) / dur
    if not 0 <= u <= 1:
        return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a = int(255 * (1 - u) ** 1.5)
    for k in range(9):
        ang = k * 2 * math.pi / 9 + 0.3
        rr = size * (40 + 120 * out_back(u * 1.4))
        r = size * (55 + 25 * math.sin(k * 2.1)) * (1 - 0.5 * u)
        cx, cy = x + rr * math.cos(ang), y + 0.75 * rr * math.sin(ang)
        d.ellipse([cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5], fill=INK + (a,))
    for k in range(9):
        ang = k * 2 * math.pi / 9 + 0.3
        rr = size * (40 + 120 * out_back(u * 1.4))
        r = size * (55 + 25 * math.sin(k * 2.1)) * (1 - 0.5 * u)
        cx, cy = x + rr * math.cos(ang), y + 0.75 * rr * math.sin(ang)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, a))
    base.alpha_composite(lay)




# ---------------------------------------------------------------- graphics (reference style)
def tag(text, fill, size=92, stroke=INK, sw=8):
    if ' > ' not in text:
        return text_img(text, 800, size, fill, stroke, sw)
    a, b = text.split(' > ')
    ia, ib = text_img(a, 800, size, fill, stroke, sw), text_img(b, 800, size, fill, stroke, sw)
    aw = int(size * 0.9)
    im = Image.new('RGBA', (ia.width + aw + ib.width, max(ia.height, ib.height)), (0, 0, 0, 0))
    im.alpha_composite(ia, (0, 0))
    im.alpha_composite(ib, (ia.width + aw, 0))
    d = ImageDraw.Draw(im)
    y = im.height // 2 + int(size * 0.05)
    x0, x1 = ia.width + int(aw * 0.12), ia.width + int(aw * 0.88)
    hw = max(3, size // 9)
    for wd, col in ((hw + sw, stroke), (hw, fill)):
        d.line([(x0, y), (x1 - size * 0.2, y)], fill=col, width=wd)
    h = size * 0.22
    d.polygon([(x1, y), (x1 - h * 1.3, y - h), (x1 - h * 1.3, y + h)], fill=fill, outline=stroke, width=max(1, sw // 2))
    return im


def two_line(a, b, fill=YEL):
    t1 = tag(a, fill, 96)
    t2 = tag(b, fill, 46, sw=5)
    im = Image.new('RGBA', (max(t1.width, t2.width), t1.height + t2.height - 10), (0, 0, 0, 0))
    im.alpha_composite(t1, ((im.width - t1.width) // 2, 0))
    im.alpha_composite(t2, ((im.width - t2.width) // 2, t1.height - 14))
    return im


@lru_cache(None)
def week_badge(text):
    t = text_img(text, 800, 66, WHITE, INK, 7)
    im = Image.new('RGBA', (100 + t.width, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for ox in (8, 40):
        d.polygon([(ox, 32), (ox + 30, 55), (ox, 78)], fill=YEL, outline=INK, width=5)
    im.alpha_composite(t, (88, 55 - t.height // 2))
    return im


@lru_cache(None)
def check_mark():
    im = Image.new('RGBA', (170, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(20, 80), (62, 120), (150, 25)]
    d.line(pts, fill=INK, width=36, joint='curve')
    d.line(pts, fill=GRN, width=22, joint='curve')
    return im


@lru_cache(None)
def qmark():
    return text_img('?', 800, 120, WHITE, INK, 9)


@lru_cache(None)
def no_sit():
    s = 230
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([8, 8, s - 8, s - 8], fill=(255, 255, 255, 240), outline=INK, width=6)
    c = s // 2
    d.rectangle([c - 70, c + 40, c + 70, c + 56], fill=(214, 168, 110), outline=INK, width=4)
    d.ellipse([c - 36, c - 20, c + 30, c + 44], fill=(240, 150, 70), outline=INK, width=5)
    d.ellipse([c - 14, c - 62, c + 34, c - 14], fill=(240, 150, 70), outline=INK, width=5)
    d.polygon([(c - 8, c - 50), (c - 4, c - 78), (c + 10, c - 58)], fill=(240, 150, 70), outline=INK)
    d.polygon([(c + 14, c - 58), (c + 28, c - 78), (c + 30, c - 50)], fill=(240, 150, 70), outline=INK)
    d.ellipse([c - 92, c - 92, c + 92, c + 92], outline=RED, width=20)
    d.line([(c - 64, c - 64), (c + 64, c + 64)], fill=RED, width=20)
    return im


def rings(base, x, y, t, t0, color=RED, n=3):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k in range(n):
        ph = ((t - t0) * 0.9 + k / n) % 1.0
        r = 40 + 110 * ph
        a = int(230 * (1 - ph))
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], outline=color + (a,), width=12)
    base.alpha_composite(lay)


def glow(base, x, y, r, alpha, color=(255, 160, 80)):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([x - r, y - r * 0.75, x + r, y + r * 0.75], fill=color + (int(110 * alpha),))
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(40)))


def shiver(base, x, y, t, alpha):
    d = ImageDraw.Draw(base)
    for k, (dx, dy) in enumerate(((-70, -40), (70, -50), (-80, 20), (80, 15))):
        j = 6 * math.sin(t * 40 + k)
        col = (90, 150, 230, int(255 * alpha))
        x0, y0 = x + dx + j, y + dy
        d.line([(x0, y0), (x0 + (14 if dx > 0 else -14), y0 - 18)], fill=col, width=9)


@lru_cache(None)
def inset_card(name, title=None, w1=None, w2=None, col=YEL):
    im, d, p = shadow_card(420, 420, r=36, fill=(246, 243, 238, 255))
    pic = Image.open(os.path.join(HERE, 'insets', name + '.png')).convert('RGBA')
    pic = pic.crop((60, 60, 540, 540)) if name != 'back' else pic.crop((120, 210, 480, 570))
    pic = pic.resize((400, 400), Image.LANCZOS)
    mask = Image.new('L', pic.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 399, 399], 30, fill=255)
    im.paste(pic, (p + 10, p + 10), mask)
    if w1:
        t1 = tag(w1, col, 72, sw=7)
        im.alpha_composite(t1, (p + 210 - t1.width // 2, p + 270))
    if w2:
        t2 = tag(w2, col, 38, sw=4)
        im.alpha_composite(t2, (p + 210 - t2.width // 2, p + 345))
    if title:
        t3 = tag(title, RED, 70, WHITE, 7)
        im.alpha_composite(t3, (p + 210 - t3.width // 2, p + 12))
    return im


@lru_cache(None)
def scare_card():
    im = inset_card('back').copy()
    d = ImageDraw.Draw(im)
    p = 30
    # umbrella (left) and vacuum (right)
    cx, cy = p + 110, p + 120
    d.pieslice([cx - 80, cy - 60, cx + 80, cy + 60], 180, 360, fill=RED, outline=INK, width=5)
    d.line([(cx, cy), (cx, cy + 90)], fill=INK, width=6)
    d.arc([cx, cy + 70, cx + 30, cy + 100], 0, 180, fill=INK, width=6)
    vx, vy = p + 330, p + 150
    d.rounded_rectangle([vx - 35, vy - 70, vx + 35, vy + 40], 18, fill=(170, 120, 220), outline=INK, width=5)
    d.ellipse([vx - 22, vy + 20, vx + 22, vy + 64], fill=(60, 60, 70), outline=INK, width=4)
    return im


def bar(base, t, t0, t1, title, hi, color, prog_t=None):
    """0..12 weeks bar with a highlighted range"""
    s, a = env(t, t0, t1)
    if a <= 0:
        return
    im = Image.new('RGBA', (860, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, x1, yb = 40, 820, 110
    d.rounded_rectangle([x0 - 8, yb - 22, x1 + 8, yb + 22], 22, fill=WHITE, outline=INK, width=5)
    lo, hi_ = hi
    if prog_t is not None:
        hi_ = lo + (hi_ - lo) * clamp((t - prog_t) / 1.4)
    xa, xb = x0 + (x1 - x0) * lo / 12, x0 + (x1 - x0) * hi_ / 12
    if xb > xa + 4:
        d.rounded_rectangle([xa, yb - 14, xb, yb + 14], 14, fill=color)
    for wk in (0, 3, 8, 12):
        x = x0 + (x1 - x0) * wk / 12
        tl = text_img(str(wk), 700, 30, INK, WHITE, 0)
        im.alpha_composite(tl, (int(x - tl.width / 2), yb + 26))
    tt = tag(title, color, 64, sw=7)
    im.alpha_composite(tt, (int((xa + max(xb, xa + 10)) / 2 - tt.width / 2), 0))
    place(base, im, W / 2, 290, s, a)


# ---------------------------------------------------------------- captions (white, soft dark outline + shadow)
def caption(base, t):
    cur = None
    for i, w in enumerate(WORDS):
        nxt = WORDS[i + 1]['s'] if i + 1 < len(WORDS) else w['e'] + 0.6
        if w['s'] - 0.03 <= t < min(nxt, w['e'] + 0.7):
            cur = w
    if not cur:
        return
    txt = re.sub(r"[^\w'’-]", '', cur['w']).lower()
    if not txt:
        return
    im = text_img(txt, 600, 84, WHITE, (40, 40, 48), 5)
    sh = Image.new('RGBA', (im.width + 40, im.height + 40), (0, 0, 0, 0))
    sh.alpha_composite(im, (20, 26))
    a = sh.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.55))
    shadow = Image.new('RGBA', sh.size, (0, 0, 0, 255))
    shadow.putalpha(a)
    shadow.alpha_composite(im, (20, 20))
    s = 1 + 0.1 * (1 - clamp((t - cur['s']) / 0.12))
    place(base, shadow, W / 2, 1320, s, 1)


def lab(base, t, im, t0, t1, key, dx=0, dy=0):
    s, a = env(t, t0, t1)
    if a > 0:
        x, y = anchor(key, dx, dy) if isinstance(key, str) else key
        place(base, im, x, y, s, a)


def badge(base, t, text, t0, t1):
    s, a = env(t, t0, t1)
    place(base, week_badge(text), 250, 300, s, a)


# ---------------------------------------------------------------- frame
def frame(f):
    global ANCH
    t = (f - 1) / FPS
    base = Image.open(os.path.join(SRC, f'f_{f:04d}.png')).convert('RGBA').resize((W, H), Image.LANCZOS)
    ANCH = json.load(open(os.path.join(SRC, f'a_{f:04d}.json')))
    # warmth glows
    a = clamp((t - T['warmth']) / 0.4) * (1 - clamp((t - T['build'] + 0.3) / 0.4))
    if a > 0:
        glow(base, *anchor('mom', 0, 160), 330, a)
    # cold floor: shiver ticks
    a = clamp((t - T['floor'] - 0.3) / 0.3) * (1 - clamp((t - T['build'] + 0.2) / 0.2))
    if a > 0:
        shiver(base, *anchor('k0', 0, -10), t, a)
    # poofs
    poof(base, *anchor('card_mid'), t, T['build'] - 0.15, 1.6)
    poof(base, *anchor('k0'), t, T['build'] - 0.15, 0.7)
    poof(base, *anchor('lump'), t, T['fabric'] - 0.1, 1.1)
    poof(base, *anchor('bowlin'), t, T['outside'] - 0.1, 1.0)
    poof(base, *anchor('k2'), t, T['outside'] - 0.1, 0.6)
    poof(base, *anchor('pee0'), t, T['learn'] - 0.3, 0.7)
    poof(base, *anchor('mush', 120, -60), t, T['food'] + 1.05, 0.9)

    lab(base, t, tag('day 1', YEL), T['day1'], T['crawl'] + 1.2, 'box', 0, -120)
    lab(base, t, two_line('12 in', '30 cm'), T['climb'] - 0.1, T['step'] + 0.2, 'wall_top', 0, -90)
    lab(base, t, tag('nesting box', ORG, 84), T['nbox'], T['huddle'] - 0.2, 'box_front', 0, -40)
    badge(base, t, 'week 1', T['week1'], T['lamp'] - 0.4)
    lab(base, t, two_line('90 °F', '32 °C'), T['ninety'], T['lamp'] - 0.4, (W / 2, 520))
    lab(base, t, two_line('3 ft', '90 cm'), T['high'], T['corner'] + 0.6, 'lamp_mid', 90, 0)
    lab(base, t, tag('heat lamp', RED, 84, WHITE, 8), T['lamplbl'], T['hard'] - 0.3, 'lamp', 0, -40)
    # blanket: lost kitten, suffocation rings
    s, a = env(t, T['findout'], T['suff'] - 0.1)
    if a > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        x, y = anchor('lump')
        ImageDraw.Draw(lay).ellipse([x - 90, y - 70, x + 90, y + 70], outline=INK + (int(255 * a),), width=7)
        base.alpha_composite(lay)
    if T['suff'] - 0.05 < t < T['fabric'] - 0.1:
        rings(base, *anchor('lump'), t, T['suff'])
        lab(base, t, tag('!', RED, 140, INK, 9), T['suff'], T['fabric'] - 0.2, 'lump', 0, -150)
    # stretched tight: yellow arrows pulling out to the corners
    s, a = env(t, T['tight'] - 0.1, T['washed'] + 0.2)
    if a > 0:
        c = anchor('bed_c')
        for k in ('bed_l', 'bed_r', 'bed_f', 'bed_b'):
            p = anchor(k)
            q0 = (c[0] + (p[0] - c[0]) * 0.45, c[1] + (p[1] - c[1]) * 0.45)
            arrow(base, q0, p, YEL, clamp((t - T['tight'] + 0.1) / 0.35), 14, a)
    lab(base, t, tag('washable bedding', GRN, 76), T['bedlbl'], T['drinks'] - 0.3, 'box_front', 0, -60)
    # water bowl: splash rings
    if T['fall'] + 0.6 < t < T['outside'] - 0.1:
        rings(base, *anchor('bowlin', 0, 30), t, T['fall'], (90, 170, 245), 2)
    lab(base, t, check_mark(), T['outside'] + 0.9, T['eating'] - 0.2, 'feed', 0, -170)
    lab(base, t, qmark(), T['eating'], T['smallest'] - 0.2, 'mom', 0, 60)
    # scale cards
    s, a = env(t, T['weigh'] + 0.3, T['gain'] - 0.1, fade=0.01)
    place(base, inset_card('scale_ok', None, '100 g', '3.5 oz'), W / 2, 480, s * 1.2, a)
    s, a = env(t, T['gain'], T['double'] - 0.1, pop=0.15, fade=0.01)
    place(base, inset_card('scale_low', None, '80 g', '2.8 oz', RED), W / 2, 480, max(s, a) * 1.2, a)
    s, a = env(t, T['double'], T['peeing'] - 0.2, pop=0.15)
    title = 'scale' if t > T['scalelbl'] else None
    place(base, inset_card('scale_big', title, '100 > 200 g', '3.5 > 7 oz'), W / 2, 480, max(s, a) * 1.2, a)
    lab(base, t, qmark(), T['peeing'], T['weeks3'] - 0.1, 'mom', 0, 60)
    lab(base, t, tag('3 weeks', WHITE, 76), T['weeks3'], T['licks'] - 0.2, 'mom', 0, -40)
    if T['trapped'] < t < T['rail'] - 0.2:
        rings(base, *anchor('trapped'), t, T['trapped'])
    lab(base, t, two_line('3 in', '7.5 cm'), T['inches'], T['leans'] - 0.2, 'rail', 0, -110)
    if T['safe'] - 0.1 < t < T['sitting'] - 0.1:
        rings(base, *anchor('rail_gap'), t, T['safe'], GRN, 2)
    lab(base, t, no_sit(), T['sitting'], T['guard'] + 0.9, 'rail', 0, -80)
    lab(base, t, tag('guardrail', CYA, 84), T['guard'], T['day10'] - 0.2, 'rail', 0, -230)
    badge(base, t, 'day 10', T['day10'], T['week3'] - 0.3)
    badge(base, t, 'week 3', T['week3'], T['pen'] - 0.2)
    lab(base, t, tag('playpen', YEL, 84), T['penlbl'], T['pee'] - 0.2, 'pen', 0, -150)
    lab(base, t, tag('litter box', CYA, 84), T['litterlbl'], T['week4'] - 0.2, 'litter', 0, -150)
    badge(base, t, 'week 4', T['week4'], T['hiss'] - 0.2)
    s, a = env(t, T['hiss'] + 0.2, T['food'] - 0.4)
    if a > 0:
        x, y = anchor('mom_head')
        d = ImageDraw.Draw(base)
        for k in range(3):
            ang = -0.9 + k * 0.6
            r0, r1 = 70, 115 + 10 * math.sin(t * 20 + k)
            d.line([(x + r0 * math.cos(ang), y + r0 * math.sin(ang)), (x + r1 * math.cos(ang), y + r1 * math.sin(ang))],
                   fill=RED + (int(255 * a),), width=10)
    lab(base, t, tag('kitten mush', ORG, 84), T['mushlbl'], T['between'] - 0.2, 'mush', 0, -190)
    bar(base, t, T['between'] + 0.2, T['room'] + 0.4, '2–7 weeks', (2, 7), ORG)
    s, a = env(t, T['scare'] - 0.3, T['toys'] - 0.2)
    place(base, scare_card(), W - 290, 520, s, a)
    # vet: syringe
    s, a = env(t, T['shots'] - 0.1, T['week8'] - 0.2)
    if a > 0:
        lay = Image.new('RGBA', (360, 120), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle([60, 30, 250, 90], 14, fill=(220, 240, 255), outline=INK, width=6)
        d.rectangle([70, 42, 180, 78], fill=BLU)
        d.line([(250, 60), (340, 60)], fill=INK, width=7)
        d.line([(20, 60), (60, 60)], fill=INK, width=12)
        d.line([(20, 30), (20, 90)], fill=INK, width=12)
        x, y = anchor('k3head')
        place(base, lay.rotate(25, expand=True), x + 230, y - 40, s, a)
    badge(base, t, 'week 8', T['week8'], T['themselves'] - 0.2)
    bar(base, t, T['never'] - 0.2, T['raising'] - 0.1, 'with mom', (0, 8), GRN, prog_t=T['never'])
    caption(base, t)
    base.convert('RGB').save(os.path.join(OUT, f'c_{f:04d}.png'), compress_level=1)


if __name__ == '__main__':
    a = sys.argv[1:]
    nf = int(math.ceil(DUR * FPS))
    f0, f1 = (int(a[0]), int(a[1])) if len(a) >= 2 else (1, nf)
    for f in range(f0, f1 + 1):
        if os.path.exists(os.path.join(OUT, f'c_{f:04d}.png')) and not os.environ.get('FORCE'):
            continue
        if os.path.exists(os.path.join(SRC, f'f_{f:04d}.png')):
            frame(f)
