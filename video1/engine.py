"""engine.py - the board animation. A VSim takes the logged game steps (game/rules.py events) plus a start time for each
step, works out when everything happens (moves, powers, captures, the power turn, checks) and can draw the board at any
moment. Also: monster drawing on the board (draw_bug), normal pieces, backdrops, side-panel helpers, the camera.
Theme words and colours come from theme.py, the monster art from monsters.py (interface: see monsters.py)."""
import math, random
import chess, skia
from fx import *
from fx import _img
import fx
import artkit
import monsters as M
import theme as TH

fx.GOO = list(getattr(TH, 'GOO', fx.GOO))

BX, BY, SQ = 470, 40, 125
MV = .27
S = chess.parse_square
ACC, BGS = dict(TH.ACC), dict(TH.BGS)
HGT = dict(pup=1.0, prowler=1.14, howler=1.22, brute=1.16, alpha=1.32, silver=.9)
MON_KINDS = ('pup', 'prowler', 'howler', 'brute', 'alpha')
KIND = dict(p='pup', n='prowler', b='howler', r='brute', q='alpha')
FEAR = 2
VEN = 0xFFFFB020


def sqc(sq): return BX + ((sq & 7) + .5) * SQ, BY + (7.5 - (sq >> 3)) * SQ


def at(sq, dx=0, dy=0):
    x, y = sqc(S(sq) if isinstance(sq, str) else sq)
    return x + dx, y + dy


# ------------------------------------------------------------------ art
def draw_bug(c, kind, x, yb, h, t, seed=0, sx=1., sy=1., lean=0., act=0., flip=False):
    """any bug with its base centre at (x, yb): a cached picture when it is small, the live drawing when it is big"""
    c.save()
    c.translate(x, yb)
    if lean: c.rotate(lean)
    if flip: sx = -sx
    if sx != 1 or sy != 1: c.scale(sx, sy)
    if h * abs(c.getTotalMatrix().getScaleY()) > 440: M.draw(c, kind, 0, 0, h, t + seed, act)
    else: c.drawImageRect(M.sprite(kind, t + seed, act, 360), skia.Rect.MakeXYWH(-.75 * h, -1.1 * h, 1.5 * h, 1.12 * h), SMP)
    c.restore()



def big_image(kind, px=1000):
    """one large still picture (for dark outlines and breaking pieces); same layout as a sprite"""
    k = ('big', kind, px)
    if k not in _img:
        s = skia.Surface(int(px * 1.5), int(px * 1.12))
        sc = s.getCanvas()
        sc.clear(0)
        M.draw(sc, kind, px * .75, px * 1.1, px, 1.1)
        _img[k] = s.makeImageSnapshot().withDefaultMipmaps()
    return _img[k]


def draw_std(c, sym, x, yb, w, sy=1., a=1., img=None, sx=1.):
    h = w * 1.1
    p = skia.Paint()
    if a < 1: p.setAlpha(int(a * 255))
    c.drawImageRect(img or std(sym), skia.Rect.MakeXYWH(x - w * sx / 2, yb + h * .04 - h * sy, w * sx, h * sy), SMP, p)


def board_squares(c, x0, y0, sq, n=8, m=8, coords=True, off=0, frame=0xFF6B3A1E):
    c.drawRRect(rrect(x0 - 14, y0 - 14, n * sq + 28, m * sq + 28, 14), paint(0xFF120A18))
    c.drawRRect(rrect(x0 - 8, y0 - 8, n * sq + 16, m * sq + 16, 9), paint(frame, 4))
    for i in range(n):
        for j in range(m):
            lt = (i + j + off) % 2 == 0
            c.drawRect(skia.Rect.MakeXYWH(x0 + i * sq, y0 + j * sq, sq + .5, sq + .5), paint(0xFFECEBD2 if lt else 0xFF6E9560))
            if coords:
                cc = 0xFF6E9560 if lt else 0xFFECEBD2
                if j == m - 1: label(c, 'abcdefgh'[i], x0 + (i + 1) * sq - 8, y0 + (j + 1) * sq - 9, sq * .15, cc, 'bold', 'r')
                if i == 0: label(c, str(m - j), x0 + 7, y0 + j * sq + sq * .18, sq * .15, cc, 'bold')


def scared_face(c, sym, x, yb, w, t, a):
    """wide eyes and a sweat drop on a piece that is too scared to move"""
    hx, hy = dict(p=(0, .70), n=(-.1, .75), b=(0, .68), r=(0, .72), q=(0, .48), k=(0, .48))[sym.lower()]
    ex, ey = x + hx * w, yb - hy * w
    r = w * .085 * back(a, 2.2)
    if r <= 0: return
    for sx in (-1, 1):
        c.drawCircle(ex + sx * r * 1.15, ey, r + 2.5, paint(INK))
        c.drawCircle(ex + sx * r * 1.15, ey, r, paint(WHITE))
        c.drawCircle(ex + sx * r * 1.15 + math.sin(t * 40) * 1.2, ey, r * .34, paint(INK))
    c.drawOval(skia.Rect.MakeXYWH(ex - r * .55, ey + r * 1.5, r * 1.1, r * 1.3), paint(INK))
    k = (t * 1.3) % 1
    dx, dy = ex + w * .3, ey - w * .12 + k * w * .28
    d = skia.Path()
    d.moveTo(dx, dy - w * .09)
    d.quadTo(dx + w * .06, dy, dx, dy + w * .035)
    d.quadTo(dx - w * .06, dy, dx, dy - w * .09)
    c.drawPath(d, paint(alpha(INK, 1 - k), 5))
    c.drawPath(d, paint(alpha(0xFF8FE3FF, 1 - k)))


def dust(c, x, y, age, seed, size=1.):
    if not 0 <= age < .8: return
    rnd = random.Random(seed)
    k = age / .8
    for i in range(11):
        a = rnd.uniform(math.pi * 1.02, math.pi * 1.98)
        d = SQ * size * rnd.uniform(.2, .85) * eout(k)
        c.drawCircle(x + math.cos(a) * d * 1.3, y + math.sin(a) * d * .45, SQ * size * rnd.uniform(.07, .16) * (1 + k),
                     paint(alpha(0xFFD9C7A8, .62 * (1 - k)), 0, 3))


def crumbs(c, x, y, age, seed, col=0xFF4D4852):
    if not 0 <= age < .9: return
    rnd = random.Random(seed)
    for i in range(12):
        vx, vy = rnd.uniform(-190, 190), rnd.uniform(-300, -80)
        s = rnd.uniform(4, 10) * (1 - age / .9)
        px, py = x + vx * age, y + vy * age + 620 * age * age
        c.save()
        c.translate(px, py)
        c.rotate(age * rnd.uniform(-500, 500))
        c.drawRect(skia.Rect.MakeXYWH(-s - 1.5, -s - 1.5, 2 * s + 3, 2 * s + 3), paint(INK))
        c.drawRect(skia.Rect.MakeXYWH(-s, -s, 2 * s, 2 * s), paint(col))
        c.restore()


def streak(c, x0, y0, x1, y1, a, dur=.55, col=0xFFFF6A3D):
    """speed lines of a strike, from (x0, y0) to (x1, y1)"""
    if not 0 <= a < dur: return
    k = a / dur
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    for j, off in enumerate((-22, -8, 8, 22)):
        f0, f1 = clamp(k * 1.6 - .35 - .05 * j), clamp(k * 1.6 + .1 - .05 * j)
        c.drawLine(lerp(x0, x1, f0) + nx * off, lerp(y0, y1, f0) + ny * off, lerp(x0, x1, f1) + nx * off, lerp(y0, y1, f1) + ny * off,
                   paint(alpha(col if j % 2 else 0xFFFFFFFF, (1 - k) * .9), 7 - abs(off) * .15))


# ------------------------------------------------------------------ the animated game
GLOW, GLOW_L = TH.GLOW, TH.GLOW_L                 # the power-turn glow
PT = TH.POWER_TURN
POP = dict(dict(hunt='BITE {n}', freeze='FROZEN!', brave='FEAR BROKEN!', turned='TURNED!'), **getattr(TH, 'POP', {}))
EYE_GLOW_COL, EYE_IRIS = getattr(TH, 'TELL_EYES', (0xFFFFC21A, 0xFFFFD84A))
claw_marks = getattr(M, 'claw_marks', artkit.claw_marks)
ICE, ICE_L = 0xFF7FD4FF, 0xFFDDF4FF               # fear (frozen)
BLOOD = 0xFFFF3B3B


def eyes_at(sym):
    """where the head of a standard piece is (fraction of its width, up from the base)"""
    return dict(p=(0, .70), n=(-.1, .75), b=(0, .68), r=(0, .72), q=(0, .48), k=(0, .48))[sym.lower()]


def tell_eyes(c, sym, x, yb, w, t, a=1., seed=0):
    """the tell outside the power turn: two small glowing eyes (theme.TELL_EYES) on a normal-looking white piece"""
    hx, hy = eyes_at(sym)
    ex, ey = x + hx * w, yb - hy * w
    blink = 1. if (t * .7 + seed * .37) % 3.1 > .12 else .2
    k = (.62 + .38 * math.sin(t * 3.3 + seed)) * a
    for sx in (-1, 1):
        px = ex + sx * w * .085
        glow_circle(c, px, ey, w * .11, EYE_GLOW_COL, .55 * k)
        c.drawOval(skia.Rect.MakeXYWH(px - w * .036, ey - w * .026 * blink, w * .072, w * .052 * blink), paint(alpha(INK, .9 * a)))
        c.drawOval(skia.Rect.MakeXYWH(px - w * .027, ey - w * .019 * blink, w * .054, w * .038 * blink), paint(alpha(EYE_IRIS, a)))
        c.drawCircle(px, ey, w * .008, paint(alpha(INK, a)))


def sound_rings(c, x, y, x1, y1, a, col=ICE):
    """howl waves travelling from (x, y) to (x1, y1)"""
    L = math.hypot(x1 - x, y1 - y) or 1
    ang = math.degrees(math.atan2(y1 - y, x1 - x))
    for j in range(4):
        b = a - j * .1
        if not 0 <= b < .7: continue
        f = eout(b / .7)
        px, py = lerp(x, x1, f), lerp(y, y1, f)
        r = SQ * (.28 + .3 * f)
        c.save()
        c.translate(px, py)
        c.rotate(ang)
        o = skia.Rect.MakeXYWH(-r * .5, -r, r, r * 2)
        c.drawArc(o, -60, 120, False, paint(alpha(INK, .5 * (1 - b / .7)), 13))
        c.drawArc(o, -60, 120, False, paint(alpha(col if j % 2 else ICE_L, 1 - b / .7), 7))
        c.restore()


def ash(c, x, y, age, seed):
    """a monster burning up (the final-battle weakness): flames, embers and smoke"""
    if not 0 <= age < 1.6: return
    rnd = random.Random(seed)
    k = age / 1.6
    for i in range(16):
        vx, vy = rnd.uniform(-60, 60), rnd.uniform(-260, -120)
        px, py = x + vx * age + math.sin(age * 6 + i) * 10, y + vy * age
        r = rnd.uniform(6, 15) * (1 - k)
        c.drawCircle(px, py, r + 3, paint(alpha(0xFF3A1A0A, .6 * (1 - k))))
        c.drawCircle(px, py, r, paint(alpha((0xFFFF8A1A, 0xFFFFD23C, 0xFFFF4A1A)[i % 3], 1 - k)))
    for i in range(7):
        px, py = x + rnd.uniform(-40, 40) + math.sin(age * 3 + i) * 18, y - 40 - age * rnd.uniform(90, 170)
        c.drawCircle(px, py, SQ * rnd.uniform(.12, .22) * (.6 + k), paint(alpha(0xFF6A6470, .45 * (1 - k)), 0, 6))


class U:
    def __init__(s, id, sym, kind, sq, born=-99.):
        s.id, s.born = id, born
        s.syms, s.kinds = [(-99., sym)], [(-99., kind)]
        s.moves = [(-99., 0., [sq])]            # (start, duration, path of squares)
        s.died = None                            # (time, how, data)
        s.by = None
        s.high, s.dart = set(), set()            # start times of high jumps and dashes
        s.fear = []                              # [(time, Stockfish moves it stays frozen)]
        s.acts = []                              # [(time, what, data)]

    def last(s, lst, t):
        v = lst[0][1]
        for tt, x in lst:
            if tt <= t: v = x
        return v

    def sym(s, t): return s.last(s.syms, t)
    def kind(s, t): return s.last(s.kinds, t)
    def frozen(s, t): return s.last([(-99., 0)] + s.fear, t)

    def square(s, t):
        q = s.moves[0][2][-1]
        for t0, d, path in s.moves:
            if t0 + d * .6 <= t: q = path[-1]
        return q

    def pos(s, t):
        """x, y on the ground, height above it, squash"""
        cur = s.moves[0]
        for m in s.moves:
            if m[0] <= t: cur = m
        t0, d, path = cur
        x, y = sqc(path[-1])
        if d and t < t0 + d:
            f = (t - t0) / d
            (xa, ya), (xb, yb) = sqc(path[0]), sqc(path[-1])
            if t0 in s.dart:
                g = f ** .6
                return lerp(xa, xb, g), lerp(ya, yb, g), math.sin(f * math.pi) * SQ * .2, 1
            hi = t0 in s.high
            f = f if hi else eio(f)
            jump = SQ * (1.1 if hi else .42 if s.sym(t) in 'nN' else .14)
            return lerp(xa, xb, f), lerp(ya, yb, f), math.sin(f * math.pi) * jump, 1 + (.16 if hi else .1) * math.sin(f * math.pi)
        if d and t < t0 + d + .22: return x, y, 0, 1 - (.24 if t0 in s.high else .12) * math.sin((t - t0 - d) / .22 * math.pi)
        return x, y, 0, 1


TR = .6        # how long the change into monsters takes at the start of a power turn


class VSim:
    def __init__(s, theme=1, frame=0xFF6B3A1E):
        s.u, s.theme, s.frame = {}, theme, frame
        s.demo = False
        s.nights, s.pops, s.hunts, s.howls, s.rampages, s.bites, s.burns, s.lunges, s.hl, s.checks, s.steps = ([] for _ in range(11))
        s.sfx, s.stt, s.cue = [], [], {}
        s.silver = False
        s.turn_text = True

    def add(s, id, sym, kind, sq, born=-99.):
        s.u[id] = U(id, sym, kind, S(sq) if isinstance(sq, str) else sq, born)
        return s.u[id]

    @classmethod
    def from_state(cls, st, theme, born=-99.):
        v = cls(theme)
        v.silver = st.silver
        v.turn_word = PT['flash2'] if getattr(st, 'cycle', 3) == 2 else PT['flash']
        for sq, un in st.units.items():
            u = v.add(un.id, st.b.piece_at(sq).symbol(), un.kind, sq, born)
            if un.stuck: u.fear.append((born, un.stuck))
        return v

    # -------------------------------------------------- power turn on / off
    def night(s, t):
        """0 = normal chess, 1 = power turn (the monsters are awake)"""
        k = 0.
        for a, b in s.nights:
            if t < a: continue
            up = clamp((t - a) / TR)
            down = 1. if b is None else clamp(1 - (t - b) / .4)
            k = max(k, min(up, down))
        return k

    def step(s, e, t, cue=None, dur=None):
        """schedule one logged step starting at time t; returns when the action is over.
        cue: {'pt' / 'lunge' / 'hunt' / 'howl' / 'rampage' / 'bite' / 'burn': [exact times]} (to hit a spoken word)"""
        cue = cue or {}

        def when(name, default, k=0):
            v = cue.get(name) or []
            return v[k] if k < len(v) else default
        ev = list(e['events'])
        for j in range(len(ev) - 1):          # a power hop eats when it lands: put each capture after its hop
            if ev[j]['type'] == 'capture' and ev[j].get('hop') in ('lunge', 'hunt', 'rampage') and ev[j + 1]['type'] == 'move':
                ev[j], ev[j + 1] = ev[j + 1], ev[j]
        if e['side'] == 'w':
            if s.nights and s.nights[-1][1] is None: s.nights[-1][1] = t          # the power turn ends: they look normal again
            if e.get('pt'):
                tm = when('pt', t)
                s.nights.append([tm, None])
                s.sfx += [(tm, 'powerturn'), (tm + .25, 'transform')]
                t = max(t, tm + TR)
        arr = last = tend = tkill = t
        moved = False
        nhop = 0
        for x in ev:
            k = x['type']
            if k == 'move':
                m = s.u[x['id']]
                how = x.get('hop')
                if how == 'lunge':
                    d = .5
                    st0 = max(t, when('lunge', t + .15 + d) - d)
                    m.high.add(st0)
                elif how == 'hunt':
                    d = .36
                    st0 = max(t if not nhop else last + .1, when('hunt', (t + .15 if not nhop else last + .1) + d, nhop) - d)
                    m.high.add(st0)
                    nhop += 1
                elif how == 'rampage':
                    d = .22
                    st0 = max(t if not nhop else last + .05, when('rampage', (t + .2 if not nhop else last + .05) + d, nhop) - d)
                    m.dart.add(st0)
                    nhop += 1
                else:
                    d = dur or MV
                    st0 = t if not moved else t + .1
                m.moves.append((st0, d, [x['frm'], x['to']]))
                if not moved:
                    s.hl.append((st0, x['frm'], x['to'], e['side'] == 'w'))
                    s.sfx.append((st0, {'lunge': 'pounce', 'hunt': 'pounce', 'rampage': 'charge'}.get(how, 'slide')))
                elif how == 'hunt': s.sfx.append((st0, 'pounce'))
                elif how == 'rampage': s.sfx.append((st0, 'sprint'))
                arr = last = st0 + d
                s.sfx.append((st0 + d, 'land'))
                moved = True
                tend = max(tend, st0 + d)
            elif k == 'capture':
                v, by = s.u[x['id']], s.u[x['by']]
                mon = by.kind(t) in MON_KINDS and e.get('pt')
                td = last - .04
                if x.get('hop') == 'bite': td = when('bite', t + .55) + .08
                v.died = (td, 'munched' if mon else 'smash', sqc(x['sq']))
                v.by = x['by']
                tkill = max(tkill, td)
                s.sfx.append((td, 'chomp' if mon else 'capture'))
            elif k == 'lunge':
                s.lunges.append((last, x['to'], x['id']))
                s.u[x['id']].acts.append((last - .5, 'leap', None))
                s.sfx.append((last - .45, 'growl'))
                tend = max(tend, last + .6)
            elif k == 'hunt':
                lands = [mv[0] + mv[1] for mv in s.u[x['id']].moves[-x['bites']:]]
                s.hunts.append((lands, list(x['path']), x['id']))
                s.u[x['id']].acts.append((lands[0] - .4, 'hunt', lands[-1]))
                s.sfx.append((lands[0] - .3, 'growl'))
                tend = max(tend, lands[-1] + .7)
            elif k == 'howl':
                th = when('howl', t + .45)
                s.u[x['id']].acts.append((th - .35, 'howl', None))
                s.howls.append((th, x['sq'], [v[0] for v in x['victims']], x['id']))
                for j, (sq, i, sym) in enumerate(x['victims']):
                    tf = th + .35 + .06 * j
                    s.u[i].fear.append((tf, FEAR))
                    s.u[i].acts.append((tf, 'shiver', None))
                    s.sfx.append((tf, 'freeze'))
                s.hl.append((th - .35, x['sq'], x['sq'], True))
                s.sfx.append((th - .3, 'howl'))
                arr = last = th + .4
                tend = max(tend, th + 1.25)
            elif k == 'rampage':
                mv = s.u[x['id']].moves[-(len(x['path']) - 1):]
                s.rampages.append((mv[0][0], list(x['path']), x['id'], [m[0] + m[1] for m in mv]))
                s.u[x['id']].acts.append((mv[0][0] - .3, 'rampage', last))
                s.sfx.append((mv[0][0] - .3, 'roar'))
                tend = max(tend, last + .8)
            elif k == 'bite':
                tb = when('bite', t + .55)
                s.u[x['id']].acts.append((tb - .35, 'bite', None))
                s.bites.append((tb, x['sq'], x['to'], x['turned'], x['vid']))
                s.hl.append((tb - .35, x['sq'], x['to'], True))
                s.sfx.append((tb, 'bite'))
                if x['turned']:
                    v = s.u[x['vid']]
                    v.syms.append((tb + .2, x['sym'].upper()))
                    v.kinds.append((tb + .2, KIND.get(x['sym'].lower())))
                    v.acts.append((tb, 'turn', None))
                    v.fear.append((tb + .2, 0))
                    s.sfx.append((tb + .2, 'turn', 2))
                    s.pops.append((tb + .35, x['to'], POP['turned'], ACC[5], 1.1))
                arr = last = tb + .3
                tkill = max(tkill, tb + .1)
                tend = max(tend, tb + 1.2)
            elif k == 'burn':
                tb = when('burn', max(tend, last) + .3)
                un = s.u[x['id']]
                un.died, un.by = (tb, 'burned', None), None
                s.burns.append((tb, x['sq']))
                s.pops.append((tb + .15, x['sq'], TH.WEAKNESS['burn'], TH.WEAKNESS['col'], 1.3))
                s.sfx += [(tb, 'burn')]
                tkill = max(tkill, tb)
                tend = max(tend, tb + 1.5)
            elif k == 'brave':
                s.pops.append((arr + .05, x['sq'], POP['brave'], ICE_L, 1.))
            elif k == 'promote':
                un = s.u[x['id']]
                un.syms.append((arr, x['sym']))
                un.kinds.append((arr, None))
                un.acts.append((arr, 'promote', None))
                s.sfx.append((arr, 'promote'))
        st = e['status']
        s.stt.append(max(arr, tkill))
        stuck = {int(k): v for k, v in st['stuck'].items()}
        howled = {v[1] for x in ev if x['type'] == 'howl' for v in x['victims']}
        for i, un in s.u.items():
            if un.died is None and un.fear and un.fear[-1][1] != stuck.get(i, 0) and i not in howled:
                un.fear.append((arr + .15, stuck.get(i, 0)))
        b = chess.Board(e['fen'])
        if b.is_check():
            s.checks.append([max(arr, tend - .35), None, list(b.checkers()), b.king(b.turn)])
        elif s.checks and s.checks[-1][1] is None: s.checks[-1][1] = arr
        if len(s.checks) > 1 and s.checks[-2][1] is None: s.checks[-2][1] = arr
        s.steps.append((t, arr, tend, e))
        return tend

    # -------------------------------------------------- drawing
    def alive(s, t): return [u for u in s.u.values() if u.born <= t and (u.died is None or t < u.died[0])]

    def board_at(s, t):
        """{square: symbol} Stockfish's screen shows"""
        return {u.square(t): u.sym(t) for u in s.alive(t)}

    def unit(s, c, u, t, x, y, lift, sy, nk):
        kind, sym = u.kind(t), u.sym(t)
        yb = y + SQ * .43 - lift
        grow = back(clamp((t - u.born) / .25), 2) if u.born > 0 else 1
        lean, sx, act = 0., 1., 0.
        for ta, w, data in u.acts:
            a = t - ta
            if w in ('howl', 'bite') and 0 <= a < 1.1: act = max(act, clamp(a / .25) * clamp((1.1 - a) / .35))
            elif w == 'leap' and 0 <= a < .9: act = max(act, clamp(a / .2) * clamp((.9 - a) / .3))
            elif w in ('hunt', 'rampage') and 0 <= a and t < data + .3: act = 1.
            elif w == 'shiver' and 0 <= a < .5: sy *= 1 - .1 * math.sin(a / .5 * math.pi)
            elif w == 'turn' and 0 <= a < 1.:
                glow_circle(c, x, y, SQ * 1.25, ACC[5], (1 - a) * .95)
                if a < .2: sx = 1 - .5 * math.sin(a / .2 * math.pi)
            elif w == 'promote' and 0 <= a < .9: glow_circle(c, x, y, SQ * 1.3, GOLD, (1 - a / .9) * .9)
        c.save()
        c.translate(x, yb)
        c.scale(grow, grow)
        c.translate(-x, -yb)
        nf = u.frozen(t)
        shx = math.sin(t * 40) * 2.5 if nf else 0
        if kind in MON_KINDS:
            # power turn: a monster. otherwise: a normal white piece with glowing eyes. In between: a flash and a pop.
            if nk > 0 and nk < 1: glow_circle(c, x, y - SQ * .2, SQ * 1.2, GLOW, math.sin(nk * math.pi) * .9)
            if nk >= .5:
                g = back(clamp((nk - .5) / .5), 2.6) if nk < 1 else 1
                draw_bug(c, kind, x, yb, SQ * HGT[kind] * g, t, u.id * .37, sx, sy * g if g < 1 else sy, lean, act)
            else:
                q = 1 - .45 * clamp(nk / .5)
                draw_std(c, sym, x, yb, SQ * 1.04, sy * q, 1., None, sx * (2 - q))
                tell_eyes(c, sym, x, yb, SQ * 1.04 * (2 - q), t, 1 - clamp(nk / .5), u.id)
        elif kind in HGT: draw_bug(c, kind, x + shx, yb, SQ * HGT[kind], t, u.id * .37, sx, sy, lean, act)
        else: draw_std(c, sym, x + shx, yb, SQ * 1.04, sy, 1., None, sx)
        if nf:
            tq = [tt for tt, v in u.fear if tt <= t][-1]
            k = back(clamp((t - tq) / .2), 3)
            if kind != 'silver': scared_face(c, sym, x + shx, yb, SQ * 1.04, t, clamp((t - tq) / .25))
            for j in range(5):            # frost
                an = j * 1.3 + u.id
                c.drawCircle(x + math.cos(an) * SQ * .38, yb - SQ * .45 + math.sin(an) * SQ * .3, 5 * k, paint(alpha(ICE_L, .8)))
            bx, by_ = x + SQ * .38, yb - SQ * 1.0 + 3 * math.sin(t * 4)
            c.drawCircle(bx, by_, 22 * k, paint(INK))
            c.drawCircle(bx, by_, 18 * k, paint(ICE))
            if k > .5: label(c, str(nf), bx, by_ + 10, 27, INK, 'title', 'c')
        c.restore()

    def draw(s, c, t, king_red=True):
        nk = s.night(t)
        board_squares(c, BX, BY, SQ, frame=s.frame)
        if nk > 0:                               # the power turn darkens the board
            c.drawRect(skia.Rect.MakeXYWH(BX, BY, SQ * 8, SQ * 8), paint(alpha(PT.get('tint', 0xFF07051A), PT.get('tint_a', .58) * nk)))
            g = skia.Paint()
            g.setShader(skia.GradientShader.MakeRadial((BX + SQ * 4, BY - SQ), SQ * 7, [alpha(GLOW, .22 * nk), 0], [0, 1]))
            c.drawRect(skia.Rect.MakeXYWH(BX, BY, SQ * 8, SQ * 8), g)
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(BX, BY, SQ * 8, SQ * 8))
        last = None
        for h in s.hl:
            if h[0] <= t: last = h
        if last:
            col = 0xFFFF9A3C if last[3] else 0xFFFFD23C
            for q, a in ((last[1], .38), (last[2], .62)):
                x, y = sqc(q)
                c.drawRect(skia.Rect.MakeXYWH(x - SQ / 2, y - SQ / 2, SQ, SQ), paint(alpha(col, a * clamp((t - last[0]) / .12))))
        ci = next((i for i, k in enumerate(s.checks) if k[0] <= t and (k[1] is None or t < k[1])), None)
        chk = None if ci is None else s.checks[ci]
        when = {} if chk is None else {q: s.cue.get((ci, q), chk[0]) for q in chk[2]}
        if chk and king_red and t >= min(when.values()):
            x, y = sqc(chk[3])
            g = skia.Paint(AntiAlias=True)
            g.setShader(skia.GradientShader.MakeRadial((x, y), SQ * .72, [0xFFFF2038, 0xCCFF2038, 0x00FF2038], [0, .5, 1]))
            c.drawRect(skia.Rect.MakeXYWH(x - SQ / 2, y - SQ / 2, SQ, SQ), g)
        for (th, sq, vic, i) in s.howls:                 # the four diagonals light up
            a = t - th
            if -.35 <= a < 1.3:
                f = 1 - abs(a) / .35 if a < 0 else clamp((1.3 - a) / .5)
                for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    fx, fy = sq & 7, sq >> 3
                    while 0 <= fx + dx < 8 and 0 <= fy + dy < 8:
                        fx, fy = fx + dx, fy + dy
                        x, y = sqc(fy * 8 + fx)
                        c.drawRect(skia.Rect.MakeXYWH(x - SQ / 2, y - SQ / 2, SQ, SQ), paint(alpha(ICE, .28 * f)))
        for (tb, a_sq, sq, turned, vid) in s.bites:
            a = t - tb
            if -.35 <= a < 1.:
                x, y = sqc(sq)
                k = .35 * (.6 + .4 * math.sin(t * 22)) if a < 0 else .6 * clamp((1 - a) / .5)
                c.drawRect(skia.Rect.MakeXYWH(x - SQ / 2, y - SQ / 2, SQ, SQ), paint(alpha(ACC[5], k)))
        c.restore()
        rows = []
        for u in s.alive(t):
            x, y, lift, sy = u.pos(t)
            rows.append((y + (.5 if lift else 0), u.id, u, x, y, lift, sy))
        rows.sort(key=lambda r: r[:2])
        for _, _, u, x, y, lift, sy in rows:
            gr = clamp((t - u.born) / .25) if u.born > 0 else 1
            c.drawOval(skia.Rect.MakeXYWH(x - SQ * .33 * gr, y + SQ * .36, SQ * .66 * gr, SQ * .13), paint(0x50000000, 0, 4))
            s.unit(c, u, t, x, y, lift, sy, nk)
        # powers on top
        for (lands, path, i) in s.hunts:
            for j, (p0, p1) in enumerate(zip(path, path[1:])):
                a = t - lands[j]
                (x0, y0), (x1, y1) = sqc(p0), sqc(p1)
                if -.36 <= a < .9:                 # the trail of the jump
                    f = clamp((a + .36) / .36)
                    pts = [(lerp(x0, x1, q), lerp(y0, y1, q) - math.sin(q * math.pi) * SQ * 1.1) for q in [f * z / 12 for z in range(13)]]
                    c.drawPath(skia.Path.Polygon(pts, False), paint(alpha(ACC[2], .7 * clamp((.9 - a) / .4)), 9))
                if 0 <= a < .8:
                    claw_marks(c, x1 + SQ * .3, y1 - SQ * .3, SQ * .8, .8 * clamp(a / .08) * clamp((.6 - a) / .3))
                    pop_text(c, POP['hunt'].format(n=j + 1), x1, y1 - SQ * (.9 + .35 * a), 40, WHITE, a, .8 - a, rot=-5 + 5 * j, glow=False)
        for (tr, path, i, lands) in s.rampages:
            for j, (p0, p1) in enumerate(zip(path, path[1:])):
                (x0, y0), (x1, y1) = sqc(p0), sqc(p1)
                streak(c, x0, y0 - SQ * .2, x1, y1 - SQ * .2, t - lands[j] + .22, .55, ACC[4])
                a = t - lands[j]
                if 0 <= a < .6: claw_marks(c, x1 + SQ * .3, y1 - SQ * .3, SQ * .9, .8 * clamp(a / .08) * clamp((.6 - a) / .3))
        for (tl, sq, i) in s.lunges:
            x, y = sqc(sq)
            dust(c, x, y + SQ * .4, t - tl, i + sq, 1.3)
            a = t - tl
            if 0 <= a < .6: claw_marks(c, x + SQ * .3, y - SQ * .3, SQ * .9, .8 * clamp(a / .08) * clamp((.6 - a) / .3))
        for (th, sq, vic, i) in s.howls:
            a = t - th
            if 0 <= a < 1.2:
                x, y = sqc(sq)
                hx, hy = x - SQ * .05, y - SQ * .75
                for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    sound_rings(c, hx, hy, hx + dx * SQ * 3.2, hy - dy * SQ * 3.2, a)
                for q in vic:
                    vx, vy = sqc(q)
                    b = a - .35
                    if 0 <= b < .8: pop_text(c, POP['freeze'], vx, vy - SQ * (.95 + .3 * b), 34, ICE_L, b, .8 - b, rot=4, glow=False)
        for (tb, a_sq, sq, turned, vid) in s.bites:
            a = t - tb
            if 0 <= a < .6:
                x, y = sqc(sq)
                for sd in (-1, 1):                 # two rows of teeth snapping shut
                    yy = y - SQ * .3 + sd * SQ * .45 * (1 - eout(a / .12))
                    for j in range(5):
                        tx = x - SQ * .4 + j * SQ * .2
                        p = skia.Path()
                        p.moveTo(tx - SQ * .08, yy)
                        p.lineTo(tx + SQ * .08, yy)
                        p.lineTo(tx, yy - sd * SQ * .22)
                        p.close()
                        c.drawPath(p, paint(alpha(INK, clamp((.6 - a) / .3)), 6))
                        c.drawPath(p, paint(alpha(WHITE, clamp((.6 - a) / .3))))
        for (tb, sq) in s.burns:
            x, y = sqc(sq)
            ash(c, x, y + SQ * .2, t - tb, sq * 7 + 1)
        for (tp, sq, txt, col, d) in s.pops:
            a = t - tp
            if 0 <= a < d:
                x, y = sqc(sq)
                pop_text(c, txt, x, max(BY + 60, y - SQ * (1.05 + .3 * a)), 48 if len(txt) < 9 else 40, col, a, d - a, rot=-4, glow=False)
        if s.turn_text:
            for (tm, _e) in s.nights:
                a = t - tm
                if 0 <= a < 1.2:
                    # drawn in screen space, so a zoomed camera can't push it off the frame
                    m = c.getTotalMatrix()
                    inv = skia.Matrix()
                    if m.invert(inv):
                        p = inv.mapXY(BX + SQ * 4, BY + SQ * 2.2)
                        k = (m.getScaleX() ** 2 + m.getSkewY() ** 2) ** .5 or 1
                        c.save()
                        c.translate(p.x(), p.y())
                        c.scale(1 / k, 1 / k)
                        pop_text(c, getattr(s, 'turn_word', PT['flash']), 0, 0, 100, GLOW, a, 1.2 - a, rot=-3)
                        c.restore()
        for u in s.u.values():
            if not u.died: continue
            td, how, data = u.died
            a = t - td
            if not 0 <= a < 1.4: continue
            x, y, _, _ = u.pos(td)
            kd, sy_ = u.kind(td - .01), u.sym(td - .01)
            w = SQ * 1.04
            if how == 'burned': continue
            if how == 'munched':
                crumbs(c, x, y - SQ * .15, a, u.id)
                crumbs(c, x, y - SQ * .1, a - .04, u.id + 50)
            elif kd in HGT and (kd not in MON_KINDS or s.night(td) >= .5):
                h = SQ * HGT[kd]
                shatter(c, big_image(kd, 360), x - .75 * h, y + SQ * .43 - 1.1 * h, 1.5 * h, 1.12 * h, x - 10, y + SQ * .3, a * 1.2, u.id * 3 + 1)
            else:
                h = w * 1.1
                shatter(c, std(sy_), x - w / 2, y + SQ * .43 + h * .04 - h, w, h, x - 10, y + SQ * .6, a * 1.35, u.id * 3 + 1)
        if chk and king_red:
            for q in chk[2]:
                a = (t - when[q]) / .22
                if a <= 0: continue
                (x0, y0), (x1, y1) = sqc(q), sqc(chk[3])
                L = math.hypot(x1 - x0, y1 - y0)
                ux, uy = (x1 - x0) / L, (y1 - y0) / L
                arrow(c, x0 + ux * 34, y0 + uy * 34, x1 - ux * 44, y1 - uy * 44, RED, a, 15)

    def shake(s, t):
        x = y = 0
        for (tr, path, i, lands) in s.rampages:
            for tl in lands:
                a = t - tl
                if 0 <= a < .5:
                    m = 14 * math.exp(-6 * a)
                    x += m * math.sin(a * 95)
                    y += m * math.cos(a * 83)
        for (tl, sq, i) in s.lunges:
            a = t - tl
            if 0 <= a < .4: y += 12 * math.exp(-8 * a) * math.sin(a * 80)
        for (lands, path, i) in s.hunts:
            for tl in lands:
                a = t - tl
                if 0 <= a < .3: y += 8 * math.exp(-9 * a) * math.sin(a * 75)
        for (tb, *_r) in s.bites:
            a = t - tb
            if 0 <= a < .4: y += 10 * math.exp(-8 * a) * math.sin(a * 80)
        for (tb, sq) in s.burns:
            a = t - tb
            if 0 <= a < .5: x += 9 * math.exp(-5 * a) * math.sin(a * 90)
        return x, y


# ------------------------------------------------------------------ backgrounds and panels
def backdrop(c, t, theme=1, danger=0.):
    g = skia.Paint()
    a, b = BGS[theme]
    a, b = mix(a, 0xFF4A0D18, danger), mix(b, 0xFF170409, danger)
    g.setShader(skia.GradientShader.MakeRadial((960, 420), 1500, [a, b], [0, 1]))
    c.drawRect(skia.Rect.MakeLTRB(-900, -700, 2900, 1800), g)
    acc = mix(ACC[theme], RED, danger)
    ln = paint(alpha(acc, .06), 2)
    for k in range(-8, 30):
        c.drawLine(k * 96, -700, k * 96, 1800, ln)
        if k < 18: c.drawLine(-900, k * 96, 2900, k * 96, ln)
    particles(c, t, theme, acc)


def particles(c, t, theme=1, acc=WHITE, n=34):
    """floating particles of the backdrop: theme.PARTICLES = one style or {stage: style}"""
    st = TH.PARTICLES.get(theme, 'dust') if isinstance(getattr(TH, 'PARTICLES', 'dust'), dict) else getattr(TH, 'PARTICLES', 'dust')
    rnd = random.Random(11 + theme)
    for i in range(n):
        x = rnd.uniform(-100, 2020)
        sp = rnd.uniform(18, 60)
        r = rnd.uniform(3, 13)
        y = 1150 - ((t * sp + rnd.uniform(0, 1300)) % 1300)
        x += math.sin(t * rnd.uniform(.4, 1.2) + i) * 16
        col = acc if i % 2 else 0xFFB8BECC
        if i % 3 == 0: c.drawCircle(x, (y * .37) % 1080, r * .22, paint(alpha(WHITE, .25 + .3 * abs(math.sin(t * 1.3 + i)))))   # stars
        elif st == 'leaves':
            c.save(); c.translate(x, y); c.rotate(t * 30 + i * 47)
            c.drawOval(skia.Rect.MakeXYWH(-r * 1.3, -r * .5, r * 2.6, r), paint(alpha(col, .25)))
            c.restore()
        elif st == 'embers':
            y2 = (y * 1.3) % 1300 - 100
            c.drawCircle(x, y2, r * .35, paint(alpha(mix(acc, 0xFFFF8A2A, .5), .45 * abs(math.sin(t * 2 + i)) + .1)))
        elif st == 'snow':
            y2 = 1300 - y - 100
            c.drawCircle(x, y2, r * .4, paint(alpha(WHITE, .3)))
        elif st == 'bubbles': c.drawCircle(x, y, r * .6, paint(alpha(acc, .3), 3))
        elif st == 'sparks':
            c.drawLine(x, y, x - r * 1.5, y + r * 4, paint(alpha(col, .3), 3))
        else: c.drawCircle(x, y, r * .45, paint(alpha(col, .22)))          # dust


def top_slime(c, t, y=6, amp=66, seed=21): goo_band(c, -260, y, t, seed, amp)


def panel(c, x, y, w, h, border=0xFF6B3A1E, r=18, fill=0xE6140C1D):
    c.drawRRect(rrect(x, y, w, h, r), paint(fill))
    c.drawRRect(rrect(x, y, w, h, r), paint(border, 3))


def avatar_host(c, x, y, s):
    c.save()
    c.clipRRect(rrect(x, y, s, s, s * .22), doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(x, y, s, s), paint(0xFFFFC93C))
    im = art(TH.HOST.get('image', 'host'))
    w = s * 1.5
    h = w * im.height() / im.width()
    c.drawImageRect(im, skia.Rect.MakeXYWH(x - s * .12, y + s * .03, w, h), SMP)
    c.restore()
    c.drawRRect(rrect(x, y, s, s, s * .22), paint(INK, 4))


def avatar_fish(c, x, y, s, t=0, blind=False, mood='ok'):
    c.save()
    c.clipRRect(rrect(x, y, s, s, s * .22), doAntiAlias=True)
    g = skia.Paint()
    g.setShader(skia.GradientShader.MakeLinear([(x, y), (x, y + s)], [0xFF1E4F5E, 0xFF0B2230]))
    c.drawRect(skia.Rect.MakeXYWH(x, y, s, s), g)
    c.translate(x + s * .5, y + s * .53)
    c.scale(s / 100, s / 100)
    c.translate(0, 2 * math.sin(t * 2))
    p = skia.Path()
    p.moveTo(-36, 0)
    p.cubicTo(-22, -27, 14, -25, 24, -3)
    p.lineTo(40, -19)
    p.lineTo(37, 3)
    p.lineTo(40, 21)
    p.lineTo(24, 6)
    p.cubicTo(12, 26, -22, 25, -36, 0)
    p.close()
    c.drawPath(p, paint(INK, 8))
    c.drawPath(p, paint(0xFF8FE3D0))
    q = skia.Path()
    q.moveTo(-6, 10 if mood == 'bad' else 6)
    q.quadTo(4, 3 if mood == 'bad' else 14, 10, 11 if mood == 'bad' else 4)
    c.drawPath(q, paint(INK, 3.4))
    r = 9 if mood == 'bad' else 7.5
    c.drawCircle(-18, -5, r, paint(0xFFFFFFFF))
    c.drawCircle(-18, -5, r, paint(INK, 3))
    c.drawCircle(-20, -4, 2.4 if mood == 'bad' else 3.2, paint(INK))
    if blind: c.drawRRect(rrect(-38, -14, 46, 15, 4), paint(0xFF2B2230))
    c.restore()
    c.drawRRect(rrect(x, y, s, s, s * .22), paint(INK, 4))


def mini_board(c, pieces, x0, y0, sq):
    for i in range(8):
        for j in range(8):
            c.drawRect(skia.Rect.MakeXYWH(x0 + i * sq, y0 + j * sq, sq + .4, sq + .4), paint(0xFFD9DCC6 if (i + j) % 2 == 0 else 0xFF7B8F78))
    for k, sym in pieces.items():
        w = sq * 1.02
        c.drawImageRect(std(sym), skia.Rect.MakeXYWH(x0 + ((k & 7) + .5) * sq - w / 2, y0 + (7 - (k >> 3)) * sq - sq * .09, w, w * 1.1), SMP)
    c.drawRect(skia.Rect.MakeXYWH(x0, y0, sq * 8, sq * 8), paint(INK, 4))


def cam_at(keys, t):
    """keys: (time, cx, cy, zoom[, seconds])"""
    st = keys[0][1:4]
    for i, k in enumerate(keys):
        if t < k[0]: break
        d = k[4] if len(k) > 4 else .55
        prev = st if i else k[1:4]
        u = eio((t - k[0]) / d)
        st = tuple(lerp(a, b, u) for a, b in zip(prev, k[1:4]))
    return st


def apply_cam(c, cam, t, sh=(0, 0)):
    cx, cy, z = cam
    z *= 1 + .006 * math.sin(t * .9)
    c.translate(W / 2 + sh[0], H / 2 + sh[1])
    c.scale(z, z)
    c.translate(-cx + 4 * math.sin(t * .7), -cy + 3 * math.cos(t * .8))
