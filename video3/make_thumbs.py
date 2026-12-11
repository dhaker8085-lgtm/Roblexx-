"""make_thumbs.py - the thumbnail, drawn by code in the style that works for "Chess, But My Pieces Are ..." videos:
flat 2D cartoon, a front view of a green/cream board with huge squares, strong vignette, Stockfish's black king cut off at
the left edge, a chunky black queen on the left with a BIG bite out of it (cracks, flying chips, motion lines), and the
theme's light monster (monsters.THUMB) on the right biting it, the bitten chunk in its mouth. One accent colour, no text.
  python make_thumbs.py
-> deliver/thumbnail_1.jpg (1280x720, under 2 MB, for YouTube), deliver/thumbnail_1.png (1920x1080),
   deliver/thumbnail_prompts.txt (prompts for ChatGPT / Gemini / any image AI in the same style, from theme.THUMB),
   qa/thumb_check.jpg (full size + the 246x138 size YouTube shows on phones: the monster and the bite must read there).
Settings: monsters.THUMB = dict(kind, h, act, flip, mouth, whiten, accent) and monsters.thumb_setup() (optional),
theme.THUMB = dict(accent, monster, accent_word, extra)."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
import numpy as np, cv2, skia
from fx import *
from engine import draw_std, scared_face, std
import monsters as M
import theme as TH

GREEN, CREAM = 0xFF618D46, 0xFFE2DEBB
MT = dict(dict(kind='pup', h=760, act=1., flip=True, mouth=(0., -.5), whiten=.4), **getattr(M, 'THUMB', {}))
ACCENT = TH.THUMB.get('accent', MT.get('accent', 0xFF7FF4FF))


def board(c):
    """a front view of a board: horizon high up, a few huge squares"""
    hz = 300
    g = skia.Paint()
    g.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, hz)], [mix(0xFF07050C, ACCENT, .08), mix(0xFF120E1C, ACCENT, .25)]))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, hz + 2), g)
    rows, cols = 4, 7

    def pt(u, v):
        k = v ** 1.55
        return lerp(lerp(-200, -2300, k), lerp(W + 200, W + 2300, k), u / cols), lerp(hz, H + 40, k)
    for r in range(rows):
        for q in range(cols):
            p = skia.Path()
            for i, (u, v) in enumerate(((q, r / rows), (q + 1, r / rows), (q + 1, (r + 1) / rows), (q, (r + 1) / rows))): (p.lineTo if i else p.moveTo)(*pt(u, v))
            p.close()
            c.drawPath(p, paint(CREAM if (r + q) % 2 else GREEN))
    g = skia.Paint()
    g.setShader(skia.GradientShader.MakeLinear([(0, hz), (0, hz + 260)], [0xC0000000, 0x00000000]))
    c.drawRect(skia.Rect.MakeLTRB(0, hz, W, hz + 260), g)


def monster_image(h):
    """the monster as an RGBA picture (whitened if the theme's monster is dark), its base centre at (.75h, 1.1h)"""
    s = skia.Surface(int(h * 1.5), int(h * 1.12))
    sc = s.getCanvas()
    sc.clear(0)
    M.draw(sc, MT['kind'], h * .75, h * 1.1, h, 1.1, MT['act'])
    a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)
    rgb = a[:, :, :3]
    lum = rgb @ np.array([.3, .59, .11], np.float32)
    sat = (rgb.max(2) - rgb.min(2)) / 255
    k = MT.get('whiten', 0.) * np.clip((lum - 35) / 70, 0, 1) * (1 - np.clip(sat * 1.6 - .3, 0, 1))   # keep outlines, eyes, mouth
    rgb += (255 - rgb) * k[:, :, None]
    return skia.Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), colorType=skia.kRGBA_8888_ColorType)


def bite_path(cx, cy, r, teeth=7):
    """a round bite with tooth marks on its edge"""
    p = skia.Path()
    p.addCircle(cx, cy, r)
    for j in range(teeth):
        an = math.radians(110 + j * 140 / (teeth - 1))
        p.addCircle(cx + math.cos(an) * r, cy + math.sin(an) * r, r * .17)
    return p


def draw_thumb(c):
    rnd = random.Random(4)
    board(c)
    glow_circle(c, 1380, 520, 760, ACCENT, .55)
    # Stockfish's king, cut off at the left edge
    draw_std(c, 'k', 40, 1010, 640)
    c.drawRect(skia.Rect.MakeWH(W, H), paint(0x33000000))
    # the black queen with a big bite
    qx, qy, qw = 650, 1040, 640
    bx, by, br = qx + .24 * qw, qy - .8 * qw, .34 * qw
    for j in range(4):                                         # motion lines: she is knocked back
        c.drawArc(skia.Rect.MakeXYWH(qx - qw * (.78 + .08 * j), qy - qw * (.95 - .08 * j), qw * .42, qw * .8), 150, 70, False,
                  paint(alpha(WHITE, .85 - .15 * j), 14 - 2 * j))
    c.drawOval(skia.Rect.MakeXYWH(qx - qw * .5, qy - qw * .06, qw, qw * .14), paint(0x90000000, 0, 12))
    c.saveLayer()
    draw_std(c, 'q', qx, qy, qw)
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=0x55000000, BlendMode=skia.BlendMode.kSrcATop))      # blacker
    scared_face(c, 'q', qx - qw * .13, qy, qw, .3, 1.)
    for j in range(4):                                         # cracks from the bite into the queen (only on the piece)
        an = math.radians(125 + j * 30 + rnd.uniform(-6, 6))
        x0, y0 = bx + math.cos(an) * br * .95, by + math.sin(an) * br * .95
        p = skia.Path()
        p.moveTo(x0, y0)
        L = rnd.uniform(.14, .24) * qw
        for k in range(1, 4):
            p.lineTo(x0 + math.cos(an) * L * k / 3 + rnd.uniform(-14, 14), y0 + math.sin(an) * L * k / 3 + rnd.uniform(-14, 14))
        cp = paint(0xFF8A8494, 11)
        cp.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawPath(p, cp)
        cp = paint(0xFF0A0610, 6)
        cp.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawPath(p, cp)
    c.drawPath(bite_path(bx, by, br), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear))
    c.restore()
    for j in range(14):                                        # chips flying out of the bite
        an = math.radians(rnd.uniform(-80, 40))
        d = rnd.uniform(.9, 2.)
        x, y, s = bx + math.cos(an) * br * d, by + math.sin(an) * br * d, rnd.uniform(14, 34)
        p = skia.Path()
        p.moveTo(x, y - s); p.lineTo(x + s * .9, y - s * .1); p.lineTo(x + s * .2, y + s * .8); p.lineTo(x - s * .7, y + s * .2)
        p.close()
        c.drawPath(p, paint(INK, 6))
        c.drawPath(p, paint(0xFF3A3440))
    # the monster, with the chunk in its mouth
    h, mx, my = MT['h'], 1390, 1050
    im = monster_image(h)
    r = skia.Rect.MakeXYWH(mx - .75 * h, my - 1.1 * h, 1.5 * h, 1.12 * h)
    g = skia.Paint(ColorFilter=skia.ColorFilters.Blend(alpha(ACCENT, .9), skia.BlendMode.kSrcIn), ImageFilter=skia.ImageFilters.Blur(22, 22))
    c.save()
    if MT.get('flip'):
        c.translate(2 * mx, 0)
        c.scale(-1, 1)
    c.drawImageRect(im, r, SMP, g)
    c.drawImageRect(im, r, SMP)
    c.restore()
    ox, oy = MT['mouth']
    cx, cy = mx + (-ox if MT.get('flip') else ox) * h, my + oy * h
    chunk = skia.Surface(int(br * 2.4), int(br * 2.4))          # the bitten part of the queen
    cc = chunk.getCanvas()
    cc.clear(0)
    cc.translate(br * 1.2 - bx, br * 1.2 - by)
    cc.clipPath(bite_path(bx, by, br), doAntiAlias=True)
    draw_std(cc, 'q', qx, qy, qw)
    img = chunk.makeImageSnapshot()
    c.save()
    c.translate(cx - (-1 if MT.get('flip') else 1) * br * .45, cy)      # held at the side of the mouth that faces the queen
    c.rotate(-24)
    c.scale(.62, .62)
    c.drawImageRect(img, skia.Rect.MakeXYWH(-br * 1.2, -br * 1.2, br * 2.4, br * 2.4), SMP)
    c.restore()
    # strong vignette
    g = skia.Paint()
    g.setShader(skia.GradientShader.MakeRadial((1000, 560), 1250, [0, 0, 0xE0000000], [0, .55, 1]))
    c.drawRect(skia.Rect.MakeWH(W, H), g)


def prompts():
    T = TH.THUMB
    acc = T.get('accent_word', 'neon')
    base = (f"YouTube thumbnail, 16:9, flat 2D cartoon style with thick black outlines and bold cel shading, no text, no letters, "
            f"no logos. A front view of a chessboard with HUGE green (#618D46) and cream (#E2DEBB) squares filling the lower part "
            f"of the frame, low camera close to the board, strong dark vignette around the edges. On the left, a chunky glossy "
            f"BLACK chess queen with a terrified face is being bitten: a big round bite with tooth marks is missing from her "
            f"upper right side (about a third of the piece), with cracks, flying black chips and white motion lines. The black "
            f"king is cut off by the left edge behind her. On the right, {T.get('monster', 'a white monster')}, standing on a "
            f"white chess pawn base, lunging at the queen with the bitten chunk of the queen in its mouth. The monster is much "
            f"lighter than the black pieces. Only one accent colour: a {acc} glow behind the monster and in its eyes. "
            f"{T.get('extra', '')}".strip())
    return f"""THUMBNAIL PROMPTS - {TH.TITLE}
Use one of these in an image AI. Generate 3-4, then check every result at phone size (about 246x138 pixels):
the monster must read as what it is, the bite must be obvious, the queen must be clearly black. No text on the picture.

1) ChatGPT (image generation)
{base} Make it look like a polished, high-contrast YouTube gaming thumbnail.

2) Gemini (Nano Banana)
Create an image: {base} Aspect ratio 16:9, 1920x1080, crisp clean lines, saturated colours.

3) Any image AI (Midjourney / Flux / Ideogram ...)
{base} --ar 16:9

Tip: attach deliver/thumbnail_1.png as a reference image and say "same layout and style, more polished".
"""


if __name__ == '__main__':
    os.makedirs('deliver', exist_ok=True)
    os.makedirs('qa', exist_ok=True)
    if hasattr(M, 'thumb_setup'): M.thumb_setup()
    s = skia.Surface(W, H)
    draw_thumb(s.getCanvas())
    a = cv2.cvtColor(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType), cv2.COLOR_RGBA2BGR)
    cv2.imwrite('deliver/thumbnail_1.png', a)
    small = cv2.resize(a, (1280, 720), interpolation=cv2.INTER_AREA)
    for q in (92, 88, 82, 75, 65):
        cv2.imwrite('deliver/thumbnail_1.jpg', small, [cv2.IMWRITE_JPEG_QUALITY, q])
        if os.path.getsize('deliver/thumbnail_1.jpg') < 1.9e6: break
    tiny = cv2.resize(a, (246, 138), interpolation=cv2.INTER_AREA)
    chk = cv2.resize(a, (960, 540), interpolation=cv2.INTER_AREA)
    chk[540 - 138 - 10:540 - 10, 10:256] = tiny
    cv2.rectangle(chk, (9, 540 - 139 - 10), (256, 540 - 9), (255, 255, 255), 1)
    cv2.imwrite('qa/thumb_check.jpg', chk, [cv2.IMWRITE_JPEG_QUALITY, 92])
    open('deliver/thumbnail_prompts.txt', 'w', encoding='utf8').write(prompts())
    print('deliver/thumbnail_1.jpg', round(os.path.getsize('deliver/thumbnail_1.jpg') / 1e6, 2), 'MB | deliver/thumbnail_1.png | '
          'deliver/thumbnail_prompts.txt | look at qa/thumb_check.jpg (246x138 inset bottom left)')
