"""Our own flat chess pieces, drawn from scratch on a 100x110 grid (no third-party piece set)."""
import skia, os


def rr(l, t, r, b, k=4):
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeLTRB(l, t, r, b), k, k)
    return p


def circ(x, y, r):
    p = skia.Path()
    p.addCircle(x, y, r)
    return p


def union(*ps):
    o = ps[0]
    for p in ps[1:]:
        o = skia.Op(o, p, skia.PathOp.kUnion_PathOp)
    return o


def mk(cmds):
    p = skia.Path()
    for c in cmds:
        k, a = c[0], c[1:]
        if k == 'M': p.moveTo(*a)
        elif k == 'L': p.lineTo(*a)
        elif k == 'Q': p.quadTo(*a)
        elif k == 'C': p.cubicTo(*a)
        else: p.close()
    return p


BASE = rr(19, 90, 81, 104, 5)
FOOT = mk([('M', 26, 91), ('Q', 30, 82, 38, 78), ('L', 62, 78), ('Q', 70, 82, 74, 91), ('Z',)])


def shape(k):
    cuts, lines = [], []
    if k == 'p':
        s = union(BASE, FOOT, mk([('M', 36, 80), ('Q', 45, 66, 43, 52), ('L', 57, 52), ('Q', 55, 66, 64, 80), ('Z',)]),
                  rr(34, 47, 66, 55, 4), circ(50, 34, 16.5))
    elif k == 'r':
        body = mk([('M', 31, 80), ('L', 36, 44), ('L', 64, 44), ('L', 69, 80), ('Z',)])
        top = mk([('M', 26, 20), ('L', 36, 20), ('L', 36, 28), ('L', 45, 28), ('L', 45, 20), ('L', 55, 20), ('L', 55, 28),
                  ('L', 64, 28), ('L', 64, 20), ('L', 74, 20), ('L', 74, 40), ('Q', 73, 47, 66, 47), ('L', 34, 47),
                  ('Q', 27, 47, 26, 40), ('Z',)])
        s = union(BASE, FOOT, body, top)
        lines = [mk([('M', 33, 47), ('L', 67, 47)]), mk([('M', 32, 74), ('L', 68, 74)])]
    elif k == 'b':
        head = mk([('M', 50, 16), ('C', 66, 28, 71, 42, 63, 56), ('L', 37, 56), ('C', 29, 42, 34, 28, 50, 16), ('Z',)])
        s = union(BASE, FOOT, mk([('M', 35, 80), ('Q', 44, 70, 42, 58), ('L', 58, 58), ('Q', 56, 70, 65, 80), ('Z',)]),
                  rr(33, 54, 67, 62, 4), head, circ(50, 13, 5.5))
        lines = [mk([('M', 60, 26), ('L', 49, 42)])]
    elif k == 'n':
        s = union(BASE, mk([('M', 29, 91), ('C', 27, 72, 44, 66, 47, 55), ('C', 40, 57, 37, 61, 30, 64),
                            ('C', 24, 66, 18, 61, 19, 55), ('C', 20, 47, 31, 40, 34, 30), ('C', 35, 25, 38, 21, 41, 18),
                            ('L', 42, 8), ('L', 51, 16), ('C', 69, 18, 81, 36, 78, 62), ('C', 77, 74, 73, 82, 72, 91), ('Z',)]))
        lines = [mk([('M', 47, 55), ('C', 52, 51, 54, 47, 54, 42)]), mk([('M', 61, 24), ('C', 69, 34, 71, 48, 68, 64)])]
        cuts = [circ(40, 31, 2.8), circ(24, 56, 1.6)]
    elif k == 'q':
        crown = mk([('M', 30, 70), ('L', 17, 30), ('L', 33, 50), ('L', 36, 22), ('L', 46, 48), ('L', 50, 18), ('L', 54, 48),
                    ('L', 64, 22), ('L', 67, 50), ('L', 83, 30), ('L', 70, 70), ('Z',)])
        s = union(BASE, FOOT, mk([('M', 31, 66), ('L', 69, 66), ('L', 65, 82), ('L', 35, 82), ('Z',)]), crown,
                  *[circ(x, y, 5.2) for x, y in ((16, 27), (36, 18), (50, 13), (64, 18), (84, 27))])
        lines = [mk([('M', 32, 70), ('Q', 50, 65, 68, 70)])]
    else:
        lobe = mk([('M', 50, 80), ('L', 34, 80), ('C', 30, 72, 17, 66, 17, 51), ('C', 17, 38, 36, 33, 50, 50),
                   ('C', 64, 33, 83, 38, 83, 51), ('C', 83, 66, 70, 72, 66, 80), ('Z',)])
        s = union(BASE, FOOT, lobe, rr(46.3, 8, 53.7, 46, 1.5), rr(39, 15, 61, 22.5, 1.5))
        lines = [mk([('M', 50, 78), ('C', 44, 66, 30, 66, 28, 53), ('C', 30, 46, 42, 48, 50, 62), ('C', 58, 48, 70, 46, 72, 53),
                     ('C', 70, 66, 56, 66, 50, 78)])]
    return s, lines, cuts


CACHE = {}


def piece_image(sym, px=520):
    key = (sym, px)
    if key in CACHE:
        return CACHE[key]
    white = sym.isupper()
    s, lines, cuts = shape(sym.lower())
    surf = skia.Surface(px, int(px * 1.1))
    c = surf.getCanvas()
    c.clear(0)
    c.scale(px / 100, px / 100)
    ink = 0xFF2A2730 if white else 0xFF16141A
    c.drawPath(s, skia.Paint(AntiAlias=True, Color=ink, Style=skia.Paint.kStroke_Style, StrokeWidth=6.4,
                             StrokeJoin=skia.Paint.kRound_Join))
    f = skia.Paint(AntiAlias=True)
    cols = [0xFFFFFFFF, 0xFFF3F1F4, 0xFFCFCBD4] if white else [0xFF6B6570, 0xFF4D4852, 0xFF37333C]
    f.setShader(skia.GradientShader.MakeLinear([(22, 20), (84, 100)], cols, [0, .5, 1]))
    c.drawPath(s, f)
    c.save()
    c.clipPath(s, doAntiAlias=True)
    b = skia.Path(s)
    b.offset(-9, 0)
    c.drawPath(skia.Op(s, b, skia.PathOp.kDifference_PathOp), skia.Paint(AntiAlias=True, Color=0x2E000010))
    hl = skia.Path(s)
    hl.offset(3.2, 2.5)
    c.drawPath(skia.Op(s, hl, skia.PathOp.kDifference_PathOp),
               skia.Paint(AntiAlias=True, Color=0x59FFFFFF if white else 0x30FFFFFF))
    c.restore()
    lp = skia.Paint(AntiAlias=True, Color=ink, Style=skia.Paint.kStroke_Style, StrokeWidth=2.6,
                    StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    for l in lines:
        c.drawPath(l, lp)
    c.drawLine(24, 91, 76, 91, skia.Paint(AntiAlias=True, Color=0x70000000, StrokeWidth=2))
    for q in cuts:
        c.drawPath(q, skia.Paint(AntiAlias=True, Color=ink if white else 0xFFD9D4DE))
    CACHE[key] = surf.makeImageSnapshot()
    return CACHE[key]


if __name__ == '__main__':
    os.makedirs('art/std', exist_ok=True)
    S = skia.Surface(12 * 170, 200)
    c = S.getCanvas()
    for i, s in enumerate('pnbrqkPNBRQK'):
        im = piece_image(s)
        im.save(f"art/std/{'w' if s.isupper() else 'b'}{s.lower()}.png")
        c.drawRect(skia.Rect.MakeXYWH(i * 170, 0, 170, 200), skia.Paint(Color=0xFFECEBD2 if i % 2 else 0xFF6E9560))
        c.drawImageRect(im, skia.Rect.MakeXYWH(i * 170 + 5, 8, 160, 176), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    S.makeImageSnapshot().save('art/std_preview.png')
    print('std pieces done')
