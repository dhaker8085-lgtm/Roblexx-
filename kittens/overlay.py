"""2D motion-graphics layer for the kittens video: captions, labels, badges, cards, poof clouds.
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


# ---------------------------------------------------------------- graphics
@lru_cache(None)
def badge(text, color=YEL):
    t = text_img(text, 800, 74, WHITE, INK, 7)
    im = Image.new('RGBA', (110 + t.width, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for ox in (10, 46):
        d.polygon([(ox, 30), (ox + 36, 60), (ox, 90)], fill=color, outline=INK, width=5)
    im.alpha_composite(t, (100, 60 - t.height // 2))
    return im


@lru_cache(None)
def check_badge(ok=True):
    s = 150
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if ok:
        pts = [(22, 80), (60, 118), (128, 34)]
        d.line(pts, fill=INK, width=34, joint='curve')
        d.line(pts, fill=GRN, width=20, joint='curve')
    else:
        for a, b in (((30, 30), (120, 120)), ((120, 30), (30, 120))):
            d.line([a, b], fill=INK, width=36)
        for a, b in (((30, 30), (120, 120)), ((120, 30), (30, 120))):
            d.line([a, b], fill=RED, width=22)
    return im


@lru_cache(None)
def icon(kind):
    """round white icon with a red slash: eye / ear / thermometer"""
    s = 190
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([8, 8, s - 8, s - 8], fill=WHITE, outline=INK, width=6)
    c = s // 2
    if kind == 'eye':
        d.chord([c - 62, c - 40, c + 62, c + 40], 0, 360, fill=WHITE, outline=INK, width=6)
        d.ellipse([c - 24, c - 24, c + 24, c + 24], fill=(60, 120, 200), outline=INK, width=5)
        d.ellipse([c - 9, c - 9, c + 9, c + 9], fill=INK)
    elif kind == 'ear':
        d.arc([c - 42, c - 62, c + 42, c + 40], 150, 400, fill=INK, width=9)
        d.line([(c + 18, c + 28), (c - 2, c + 58)], fill=INK, width=9)
        d.arc([c - 18, c - 30, c + 16, c + 10], 160, 360, fill=INK, width=7)
    else:
        d.rounded_rectangle([c - 15, c - 62, c + 15, c + 30], 15, fill=WHITE, outline=INK, width=5)
        d.ellipse([c - 28, c + 18, c + 28, c + 72], fill=BLU, outline=INK, width=5)
        d.rounded_rectangle([c - 6, c + 2, c + 6, c + 30], 6, fill=BLU)
    d.line([(38, 38), (s - 38, s - 38)], fill=INK, width=22)
    d.line([(38, 38), (s - 38, s - 38)], fill=RED, width=12)
    return im


@lru_cache(None)
def claw_card():
    im, d, p = shadow_card(420, 300)
    # towel loops
    y0 = p + 215
    d.rectangle([p + 20, y0, p + 400, p + 270], fill=(150, 200, 235))
    for i in range(7):
        x = p + 40 + i * 52
        d.arc([x - 22, y0 - 52, x + 22, y0 + 12], 180, 360, fill=(90, 150, 200), width=10)
    # paw with claw caught in a loop
    cx, cy = p + 200, p + 95
    d.ellipse([cx - 70, cy - 55, cx + 70, cy + 55], fill=(240, 160, 90), outline=INK, width=6)
    for k in (-40, 0, 40):
        d.ellipse([cx + k - 20, cy + 30, cx + k + 20, cy + 62], fill=(255, 180, 190), outline=INK, width=4)
    d.polygon([(cx - 6, cy + 60), (cx + 6, cy + 60), (cx + 2, y0 - 26)], fill=WHITE, outline=INK, width=4)
    d.arc([cx - 24, y0 - 52, cx + 24, y0 + 12], 180, 360, fill=RED, width=11)
    return im


@lru_cache(None)
def weight_rows(n_ok, stalled):
    rows = [('day 1', '100 g'), ('day 2', '113 g'), ('day 3', '126 g')]
    im, d, p = shadow_card(560, 90 + 92 * (len(rows) + (1 if stalled else 0)))
    t = text_img('daily weight', 700, 44, (120, 120, 120), WHITE, 0)
    im.alpha_composite(t, (p + 280 - t.width // 2, p + 18))
    for i, (dd, g) in enumerate(rows[:n_ok]):
        y = p + 80 + i * 92
        im.alpha_composite(text_img(dd, 700, 56, (90, 90, 90), WHITE, 0), (p + 40, y))
        im.alpha_composite(text_img(g, 800, 64, GRN, INK, 6), (p + 250, y - 6))
        if i:
            im.alpha_composite(text_img('+13', 700, 40, GRN, WHITE, 0), (p + 450, y + 10))
    if stalled:
        y = p + 80 + 3 * 92
        im.alpha_composite(text_img('day 4', 700, 56, (90, 90, 90), WHITE, 0), (p + 40, y))
        im.alpha_composite(text_img('126 g', 800, 64, RED, INK, 6), (p + 250, y - 6))
        im.alpha_composite(text_img('+0', 700, 40, RED, WHITE, 0), (p + 460, y + 10))
    return im


@lru_cache(None)
def vet_card():
    im, d, p = shadow_card(620, 230)
    # syringe icon
    x, y = p + 95, p + 115
    d.rounded_rectangle([x - 60, y - 22, x + 40, y + 22], 10, fill=(200, 235, 255), outline=INK, width=5)
    d.rectangle([x - 50, y - 12, x - 5, y + 12], fill=BLU)
    d.line([(x + 40, y), (x + 80, y)], fill=INK, width=6)
    d.line([(x - 60, y), (x - 85, y)], fill=INK, width=8)
    d.line([(x - 85, y - 22), (x - 85, y + 22)], fill=INK, width=8)
    im.alpha_composite(text_img('first vet visit', 800, 56, INK, WHITE, 0), (p + 200, p + 42))
    im.alpha_composite(text_img('+ vaccines', 800, 62, CYA, INK, 6), (p + 200, p + 118))
    return im


def weeks_bar(base, t, t0, t1):
    s, a = env(t, t0, t1)
    if a <= 0:
        return
    im, d, p = shadow_card(900, 200, r=40)
    xs = [p + 150, p + 450, p + 750]
    labels = ['week 8', 'week 10', 'week 12']
    yb = p + 130
    d.rounded_rectangle([xs[0], yb - 9, xs[2], yb + 9], 9, fill=(225, 230, 234))
    prog = clamp((t - T['twelve'] + 0.6) / 1.2)
    xe = xs[0] + (xs[2] - xs[0]) * prog
    d.rounded_rectangle([xs[0], yb - 9, max(xs[0] + 18, xe), yb + 9], 9, fill=ORG)
    for i, wk in enumerate(labels):
        on = xe >= xs[i] - 2
        d.ellipse([xs[i] - 20, yb - 20, xs[i] + 20, yb + 20], fill=ORG if on else WHITE, outline=INK, width=5)
        tl = text_img(wk, 800, 50, ORG if on else (170, 170, 170), INK if on else WHITE, 5 if on else 0)
        im.alpha_composite(tl, (xs[i] - tl.width // 2, p + 30))
    heart = text_img('with mom', 700, 40, (120, 120, 120), WHITE, 0)
    im.alpha_composite(heart, (p + 450 - heart.width // 2, yb + 22))
    place(base, im, W / 2, 330, s, a)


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


# ---------------------------------------------------------------- captions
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
    im = text_img(txt, 700, 92, WHITE, (24, 20, 20), 9)
    s = 1 + 0.12 * (1 - clamp((t - cur['s']) / 0.12))
    place(base, im, W / 2, 1290, s, 1)


def label(base, t, text, t0, t1, key, dx=0, dy=0, fill=CYA, stroke=INK, size=88):
    s, a = env(t, t0, t1)
    if a > 0:
        x, y = anchor(key, dx, dy) if isinstance(key, str) else key
        place(base, text_img(text, 800, size, fill, stroke, 8), x, y, s, a)


def top_badge(base, t, text, t0, t1, color=YEL):
    s, a = env(t, t0, t1)
    place(base, badge(text, color), 270, 230, s, a)


# ---------------------------------------------------------------- frame
def frame(f):
    global ANCH
    t = (f - 1) / FPS
    base = Image.open(os.path.join(SRC, f'f_{f:04d}.png')).convert('RGBA').resize((W, H), Image.LANCZOS)
    ANCH = json.load(open(os.path.join(SRC, f'a_{f:04d}.json')))

    # quiet, dim corner: gently dim the room
    dim = 0.28 * clamp((t - T['quiet'] - 0.3) / 0.6) * (1 - clamp((t - T['busy'] + 0.4) / 0.5))
    if dim > 0:
        base.alpha_composite(Image.new('RGBA', (W, H), (20, 24, 50, int(255 * dim))))

    # poof clouds
    poof(base, *anchor('kits_drawer'), t, T['morning'] - 0.15, 0.8)
    poof(base, *anchor('kits_drawer'), t, T['keepin'] - 0.12, 0.8)
    poof(base, *anchor('k0'), t, T['keepin'] - 0.12, 0.6)
    poof(base, *anchor('box_mid'), t, T['keepin'] - 0.05, 0.9)
    poof(base, *anchor('box_mid'), t, T['swap1'] + 0.1, 1.0)
    poof(base, *anchor('box_mid'), t, T['swapbox'] + 0.2, 1.4)

    # intro / drawer
    top_badge(base, t, 'day 1', T['morning'] + 0.3, T['cantsee'] - 0.4)
    for k, (kind, key) in enumerate((('eye', 'cantsee'), ('ear', 'canthear'), ('therm', 'warm1'))):
        s, a = env(t, T[key] - 0.05, T['nest'] - 0.5)
        place(base, icon(kind), 250 + 290 * k, 300, s, a)
    s, a = env(t, T['nest'] - 0.05, T['crawls'] - 0.4)
    if a > 0:
        x, y = anchor('drawer')
        place(base, check_badge(False), x, y - 30, s * 1.3, a)
    s, a = env(t, T['cries'], T['build'] - 0.4)
    if a > 0:
        x, y = anchor('k0')
        bob = 8 * math.sin(t * 9)
        place(base, text_img('!', 800, 150, RED, INK, 9), x + 60, y - 150 + bob, s, a)
    label(base, t, 'cold floor', T['cold'], T['cries'] - 0.2, 'k0', 0, 150, BLU)

    # nesting box build
    label(base, t, 'nesting box', T['build'] + 0.3, T['base'] - 0.1, (W / 2, 330), 0, 0, YEL, size=100)
    label(base, t, 'wide base', T['base'], T['walls'] - 0.1, 'box_mid', 0, 260, CYA, size=80)
    label(base, t, '3 tall walls', T['walls'], T['front'] - 0.1, 'box', 0, -230, CYA, size=80)
    label(base, t, 'low doorway', T['doorway'], T['keepin'] - 0.5, 'door', 0, 190, ORG, size=80)
    s, a = env(t, T['doorway'] + 0.2, T['keepin'] - 0.5)
    if a > 0:
        x, y = anchor('door')
        arrow(base, (x, y + 130), (x, y + 40), ORG, clamp((t - T['doorway'] - 0.2) / 0.3), 14, a)

    # bedding
    label(base, t, 'towel', T['towel'], T['claws'] - 0.2, (W / 2, 330), 0, 0, BLU)
    s, a = env(t, T['claws'], T['swap1'] - 0.1)
    place(base, claw_card(), W / 2, 380, s, a)
    s, a = env(t, T['claws'] + 0.3, T['swap1'] - 0.1)
    place(base, check_badge(False), W / 2 + 230, 260, s * 0.8, a)
    label(base, t, 'soft fleece', T['fleece'], T['layer'] - 0.1, (W / 2, 330), 0, 0, PNK)
    label(base, t, '2 layers', T['layer'], T['warmth'] - 0.4, (W / 2, 330), 0, 0, PNK)
    label(base, t, 'wash one, use one', T['wash'] - 0.2, T['warmth'] - 0.4, 'box_mid', 0, 280, WHITE, INK, 62)

    # warmth
    label(base, t, 'heating pad', T['pad'], T['snuggle'] - 0.2, 'pad', 0, -280, RED, WHITE)
    s, a = env(t, T['low'], T['snuggle'] - 0.2)
    if a > 0:
        x, y = anchor('pad', 0, 30)
        place(base, text_img('LOW', 800, 70, WHITE, (40, 170, 90), 9), x, y, s, a)
    label(base, t, 'warm', T['snuggle'], T['quiet'] - 0.4, 'warm', 0, -230, ORG, size=80)
    label(base, t, 'cool', T['cool'], T['quiet'] - 0.4, 'cool', 0, -230, BLU, size=80)
    s, a = env(t, T['cool'] + 0.2, T['quiet'] - 0.4)
    if a > 0:
        arrow(base, anchor('warm', 60, -100), anchor('cool', -70, -100), WHITE, clamp((t - T['cool'] - 0.2) / 0.4), 14, a)

    # quiet corner / too busy
    s, a = env(t, T['quiet'] + 0.3, T['busy'] - 0.4)
    place(base, text_img('quiet + dim', 800, 96, (190, 200, 255), INK, 9), W / 2, 330, s, a)
    s, a = env(t, T['busy'], T['fuel'] - 0.3)
    place(base, text_img('too busy!', 800, 96, RED, INK, 9), W / 2, 330, s, a)

    # mom's food
    label(base, t, 'kitten food', T['food'], T['outside'] - 0.2, 'food', 0, -200, ORG)
    label(base, t, '+ calories', T['calories'], T['outside'] - 0.2, 'food', 0, 170, GRN, size=78)
    label(base, t, 'outside the box', T['outside'] + 0.2, T['skip'] - 0.3, (W / 2, 330), 0, 0, GRN, size=84)
    s, a = env(t, T['bowl'] + 0.3, T['skip'] - 0.3)
    if a > 0:
        x, y = anchor('water', 0, -150)
        place(base, check_badge(True), x, y, s, a)

    # never skip: daily weight
    s, a = env(t, T['skip'] - 0.05, T['weigh'] - 0.2)
    place(base, text_img('NEVER SKIP', 800, 130, YEL, INK, 11), W / 2, 330, s, a)
    t_rows = [T['weigh'], T['weigh'] + 1.6, T['grams'] - 0.3]
    n_ok = sum(t >= x for x in t_rows)
    stalled = t >= T['stops'] + 0.2
    s, a = env(t, T['weigh'], T['day10'] - 0.5)
    if a > 0:
        place(base, weight_rows(max(1, n_ok), stalled), W / 2, 420, s, a)
    label(base, t, '+10–15 g / day', T['grams'], T['stops'] - 0.1, (W / 2, 1480), 0, 0, GRN, size=76)
    label(base, t, 'call your vet', T['vet1'] - 0.3, T['day10'] - 0.5, (W / 2, 1480), 0, 0, WHITE, RED, 84)

    # milestones
    top_badge(base, t, 'day 10', T['day10'], T['week3'] - 0.4)
    label(base, t, 'blue eyes', T['blue'], T['week3'] - 0.4, (W / 2, 420), 0, 0, BLU, size=96)
    top_badge(base, t, 'week 3', T['week3'], T['week4'] - 0.4)
    label(base, t, 'wobbly legs', T['wobbly'], T['climb'] + 0.6, (W / 2, 420), 0, 0, WHITE, size=84)
    label(base, t, 'litter box', T['litter'], T['week4'] - 0.4, 'litter', 0, -200, CYA)
    label(base, t, 'unscented', T['nonclump'] - 0.6, T['week4'] - 0.4, (W / 2, 1460), 0, 0, WHITE, size=66)
    label(base, t, 'non-clumping', T['nonclump'] - 0.1, T['week4'] - 0.4, (W / 2, 1550), 0, 0, YEL, size=66)
    top_badge(base, t, 'week 4', T['week4'], T['week6'] - 0.4)
    label(base, t, 'wet food mush', T['mush'] - 0.2, T['week6'] - 0.4, 'mush', 0, -230, ORG)
    top_badge(base, t, 'week 6', T['week6'], T['week8'] - 0.4)
    label(base, t, 'playpen', T['playpen'], T['week8'] - 0.4, 'pen', 0, -260, CYA, size=96)
    top_badge(base, t, 'week 8', T['week8'], T['learn'] - 0.3)
    s, a = env(t, T['vaccines'] - 0.4, T['learn'] - 0.3)
    place(base, vet_card(), W / 2, 500, s, a)
    weeks_bar(base, t, T['twelve'] - 0.8, T['end'] - 0.2)

    caption(base, t)
    base.convert('RGB').save(os.path.join(OUT, f'c_{f:04d}.png'), compress_level=1)


if __name__ == '__main__':
    a = sys.argv[1:]
    nf = int(math.ceil(DUR * FPS))
    f0, f1 = (int(a[0]), int(a[1])) if len(a) >= 2 else (1, nf)
    step = int(a[2]) if len(a) > 2 else 1
    for f in range(f0, f1 + 1, step):
        if os.path.exists(os.path.join(OUT, f'c_{f:04d}.png')) and not os.environ.get('FORCE'):
            continue
        if os.path.exists(os.path.join(SRC, f'f_{f:04d}.png')):
            frame(f)
