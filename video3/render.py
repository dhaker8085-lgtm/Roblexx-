"""render.py - draws the whole video from voice/timeline.json (word times + markers), script.py (text, demos), the logged
games (game/gameN.json), theme.py (all words and colours) and monsters.py (the art).
  python render.py check                       timing problems and missing markers (run this after every voice change)
  python render.py sheet qa/sheet1 [SCENE...]  contact sheets: one labelled frame per beat, one jpg per scene (all scenes
                                               if none given; scene ids: intro rules card1..6 pow1..6 game1..6 rep1..6 cta outro)
  python render.py stills qa/x T1 T2 ...       full-size frames at these times (seconds) as jpg
  python render.py full                        render everything in 2-second parts (parallel, WORKERS env, default 5) and
                                               join them into out/silent.mp4
  python render.py full resume                 only the parts that are still missing, then join
  python render.py range A B                   only the parts between A and B seconds, joined into out/range.mp4 (a test;
                                               python finish.py --range puts the matching sound on it)

Markers in the script ({...} sits in front of the word it belongs to):
  s7  s7!  s7+0.2   start game step 7 (! = camera moves in on it)          numbered steps: python game/pick.py N
  pt / lunge / hunt / howl / rampage / bite / burn   exact moment for the power turn / that power in the last step
  t:TEXT|COLOUR|SIZE|POS|SECONDS   pop-up word      sf:TEXT   Stockfish's thought (sf:!TEXT = worried)
  z:e4,1.7  z:full  z:@1400:640,1.4   camera      tag:g4|SNACK|GRN|2   ar:c8-g4|RED|1.2   hi:e4 e5|GOLD|1.5
  ff:1 / ff:0  fast-forward sign     danger / calm   red edges     chk:e7  that piece's check arrow appears now
  no:f8 h8|2  red X on squares     num:e4 f4 g4|2  numbers 1 2 3     score  pulse the score     ghost:e2|pup  a lost piece's ghost
  tumble:b2-h2  something rolls by     plan / pl:TEXT|COLOUR / planend   the plan card
  got / lost / stamp:TEXT / note:TEXT|COLOUR   (mission report)      k:name   a named moment (see below)
  COLOURS: WHITE GOLD RED GRN GLOW GLOWL ICE A1..A6 (stage accents) WEAK (the weakness) SIL VIO VIOL CYAN FISH
  POS: top top2 bot mid left right botl botr

Named moments (k:...) each scene needs (python check.py lists what is missing):
  intro  normal eyes change pawns lunge knight hunt bishop howl2 rook rampage queen bite so but silver
         optional: hook0 hook big transform freeze turn sf err beat      (sections: see scene_intro)
  rules  sf monster normal meter third wait five first last each king pawns newest final all
  card1-5  stage name fact      card6  m1 m2 m3 m4 all name silver burn (optional: dark)
  pow1-6   the demo moments of script DEMOS (at / step names)     cta  sub     outro  which n1..n5 sub (optional: growl)
"""
import sys, os, re, json, math, random, subprocess
for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(_v, '1')   # far less memory per process
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'game'))
import chess, skia
import rules
from fx import *
from engine import *
import artkit
import monsters as M
import theme as TH
import script as SC

TL = json.load(open('voice/timeline.json'))
TOTAL, FPS = TL['total'], 30
MON, MON_L = 0xFFC8D0DC, 0xFFF2F6FF          # cold grey (neutral texts)
WK = TH.WEAKNESS
WCOL, WCOL_L = WK['col'], WK['col_light']
TX = TH.TEXT
INTRO = TH.INTRO
COL = dict(AMB=VIO, VIO=VIO, VIOL=VIO_L, GAS=MON, MON=MON, SIL=MON_L, VEN=VEN, GRN=GRN, RED=RED, GOLD=GOLD, WHITE=WHITE, CYAN=CYAN,
           FISH=0xFF8FE3D0, A1=ACC[1], A2=ACC[2], A3=ACC[3], A4=ACC[4], A5=ACC[5], A6=ACC[6], GLOW=GLOW, GLOWL=GLOW_L, ICE=ICE_L,
           WEAK=WCOL)
POS = dict(top=(960, 125), top2=(960, 305), bot=(960, 965), left=(520, 200), right=(1400, 200), mid=(960, 540), botr=(1250, 960), botl=(660, 960))
NAMES, SHORT, THE, POWER, RULE, FACT = TH.NAMES, TH.SHORT, TH.THE, TH.POWER, TH.RULE, TH.FACT
SINGLE = getattr(TH, 'SINGLE', THE)
MKIND = {1: 'pup', 2: 'prowler', 3: 'howler', 4: 'brute', 5: 'alpha'}
PIECE = {1: 'pawns', 2: 'knights', 3: 'bishops', 4: 'rooks', 5: 'queen'}
CUES = ('pt', 'lunge', 'hunt', 'howl', 'rampage', 'bite', 'burn')
ARTH = {1: 300, 2: 340, 3: 350, 4: 340, 5: 380, 6: 360}       # size of each monster in the side panel
SCN = {s['id']: s for s in TL['scenes']}
ORDER = [s['id'] for s in TL['scenes']]
WIPES = set(getattr(SC, 'WIPES', []))
SFX = []      # (time, name, *extra) for audio.py
WARN = []
MARKS = {}
for m in TL['marks']: MARKS.setdefault(m['scene'], []).append((m['t'], m['m']))
for v in MARKS.values(): v.sort(key=lambda a: a[0])



def scene_range(sid):
    """a scene owns the time from its cut to the next scene's cut"""
    i = ORDER.index(sid)
    a = 0. if i == 0 else cut_time(sid)
    z = TOTAL if i + 1 == len(ORDER) else cut_time(ORDER[i + 1])
    return a, z


def cut_time(sid):
    i = ORDER.index(sid)
    if i == 0: return 0.
    prev_end, first = SCN[ORDER[i - 1]]['end'], SCN[sid]['first']
    f = .82 if sid.startswith('pow') or sid == 'game6' else .55 if sid in WIPES else .75   # a new monster gets its time on screen
    return prev_end + (first - prev_end) * f


def K(sid, name, default=None):
    for t, m in MARKS.get(sid, []):
        if m == 'k:' + name: return t
    if default is None: raise KeyError((sid, name))
    return default


def parse_text(sid):
    """pop-up words of a scene: (t0, t1, text, colour, size, pos)"""
    out = []
    for t, m in MARKS.get(sid, []):
        if not m.startswith('t:'): continue
        f = (m[2:].split('|') + [''] * 5)[:5]
        out.append([t, t + float(f[4] or 1.7), f[0], COL[f[1] or 'WHITE'], float(f[2] or 100), f[3] or 'top'])
    for i, a in enumerate(out):
        for b in out[i + 1:]:
            if b[5] == a[5] and b[0] < a[1]: a[1] = max(a[0] + .25, b[0])
    for a in out:
        w = text_w(a[2], a[4])
        if w > 1780:
            a[4] *= 1780 / w
        x, y = POS[a[5]]
        if x - text_w(a[2], a[4]) / 2 < 40 or x + text_w(a[2], a[4]) / 2 > W - 40: a.append(clamp(x, 40 + text_w(a[2], a[4]) / 2, W - 40 - text_w(a[2], a[4]) / 2))
        else: a.append(x)
        SFX.append((a[0], 'text', a[4]))
    return out


def draw_texts(c, txt, t):
    for t0, t1, s_, col, size, pos_, x in txt:
        if t0 <= t < t1:
            jx = (size > 160) * 5 * math.exp(-3 * (t - t0)) * math.sin(t * 70)
            pop_text(c, s_, x + jx, POS[pos_][1], size, col, t - t0, t1 - t)


class Span:
    """values that hold from a marker until the next one"""
    def __init__(s, sid, key): s.v = [(t, m[len(key):]) for t, m in MARKS.get(sid, []) if m.startswith(key)]

    def at(s, t, d=None):
        for tt, v in s.v:
            if tt <= t: d = v
        return d


def centre(ref):
    if ref.startswith('@'): return tuple(float(v) for v in ref[1:].split(':'))   # z:@1400:640,1.4 = a point on the canvas
    q = re.findall(r'[a-h][1-8]', ref)
    xs, ys = zip(*[sqc(S(a)) for a in q])
    return sum(xs) / len(xs), sum(ys) / len(ys) - 40


def hold_in(cx, cy, z):
    """keep the camera from showing much empty space around the board and panels"""
    hw, hh = W / 2 / z, H / 2 / z
    cx = clamp(cx, hw - 10, W - hw + 10) if hw < W / 2 else 960
    lo, hi = BY - 70 / z + hh, BY + 8 * SQ + 70 / z - hh
    return cx, (clamp(cy, lo, hi) if lo < hi else 540), z


def box_cam(e):
    """camera that frames one step"""
    sq = []
    for x in e['events']:
        for k in ('frm', 'to', 'sq', 'at'):
            if isinstance(x.get(k), int): sq.append(x[k])
        sq += [v[0] for v in x.get('victims', [])]
        sq += list(x.get('path', []))
        if x['type'] == 'howl':
            f, r = x['sq'] & 7, x['sq'] >> 3
            sq += [max(0, min(7, r + dy)) * 8 + max(0, min(7, f + dx)) for dx in (-2, 2) for dy in (-2, 2)]
    b = chess.Board(e['fen'])
    if b.is_check(): sq += [b.king(b.turn)] + list(b.checkers())
    if not sq: return 960, 540, 1.
    xs, ys = zip(*[sqc(q) for q in sq])
    span = max((max(xs) - min(xs)) / SQ, (max(ys) - min(ys)) / SQ * 1.5)
    z = clamp(8.6 / (span + 3.2), 1.04, 1.95)
    cx = clamp((max(xs) + min(xs)) / 2 + 40 / z, BX + 2.2 * SQ, BX + 6.4 * SQ)
    cy = clamp((max(ys) + min(ys)) / 2 - 30, BY + 2 * SQ, BY + 6 * SQ)
    if z < 1.12: cx, cy = lerp(960, cx, .3), lerp(540, cy, .2)
    return cx, cy, z


# ------------------------------------------------------------------ games
class Game:
    def __init__(s, stage):
        s.stage, s.sid = stage, f'game{stage}'
        s.g = json.load(open(f'game/game{stage}.json'))
        st = rules.State(stage)
        s.sim = VSim.from_state(st, stage, born=-99.)
        s.log = s.g['log']
        s.times, s.ends = {}, {}
        marks = MARKS.get(s.sid, [])
        cams = [(-9, 960, 540, 1.)]
        info = []
        for t, m in marks:
            k = re.fullmatch(r's(\d+)(!?)([+-][\d.]+)?', m)
            if k: info.append(dict(n=int(k[1]), zoom=bool(k[2]), t=t + float(k[3] or 0), cue={}))
            elif m in CUES and info: info[-1]['cue'].setdefault(m, []).append(t)
        want = list(range(len(s.log)))
        got = [i['n'] for i in info]
        if got != want: WARN.append(f'{s.sid}: steps in the script {sorted(set(want) ^ set(got))} missing or extra, or out of order: {got}')
        prev_end, zoomed = -9, False
        for j, i in enumerate(info):
            e = s.log[i['n']]
            if i['t'] < prev_end - .02:
                # two steps cannot overlap: a late one waits for the one before it
                WARN.append(f"{s.sid}: step {i['n']} ({e['san'] or e['kind']}) wanted {i['t']:.2f}, moved to {prev_end:.2f} (+{prev_end - i['t']:.2f}s)")
                i['t'] = prev_end
            end = s.sim.step(e, i['t'], cue=i['cue'])
            s.times[i['n']], s.ends[i['n']] = i['t'], end
            # the next move may start once this one has landed and its powers are nearly over
            prev_end = max(s.sim.steps[-1][1], end - .45)
            if i['zoom']:
                cams.append((i['t'] - .4,) + box_cam(e) + (.5,))
                zoomed = True
            elif zoomed:
                cams.append((max(i['t'] - .5, cams[-1][0] + .3), 960, 540, 1., .6))
                zoomed = False
        for t, m in marks:
            if m.startswith('z:'):
                a = m[2:].split(',')
                if a[0] == 'full': cams.append((t, 960, 540, 1., float(a[1]) if len(a) > 1 else .6))
                else: cams.append((t, *centre(a[0]), float(a[1]) if len(a) > 1 else 1.6, float(a[2]) if len(a) > 2 else .55))
        for t, m in marks:
            if m.startswith('chk:'):
                q = S(m[4:6])
                ci = max(i for i, k in enumerate(s.sim.checks) if k[0] <= t + .5)
                if q not in s.sim.checks[ci][2]: WARN.append(f'{s.sid}: {m} at {t:.2f} is not giving check')
                s.sim.cue[(ci, q)] = t
        s.cams = sorted([(k[0], *hold_in(*k[1:4]), *k[4:]) for k in cams], key=lambda a: a[0])
        s.mate_t = next((t for t, m in marks if re.match(r't:CHECKMATE!?\|', m)), None)     # not 'CHECKMATE?'
        s.pulse = [t for t, m in marks if m == 'score']
        s.nos = [(t, m[3:].split('|')) for t, m in marks if m.startswith('no:')]
        s.nums = [(t, m[4:].split('|')) for t, m in marks if m.startswith('num:')]
        SFX.extend((t + .14 * j, 'tick') for t, f in s.nos for j in range(len(f[0].split())))
        if s.g['won']: SFX.append((s.mate_t, 'victory'))
        s.text = parse_text(s.sid)
        s.sf, s.ff = Span(s.sid, 'sf:'), Span(s.sid, 'ff:')
        s.danger = [(t, 1. if m == 'danger' else 0.) for t, m in marks if m in ('danger', 'calm')]
        s.tags = [(t, m[4:].split('|')) for t, m in marks if m.startswith('tag:')]
        s.arrows = [(t, m[3:].split('|')) for t, m in marks if m.startswith('ar:')]
        s.his = [(t, m[3:].split('|')) for t, m in marks if m.startswith('hi:')]
        s.ghost = [(t, m[6:]) for t, m in marks if m.startswith('ghost:')]
        s.tumble = [(t, m[7:]) for t, m in marks if m.startswith('tumble:')]
        s.plan = next((t for t, m in marks if m == 'plan'), None)
        s.planend = next((t for t, m in marks if m == 'planend'), None)
        s.planl = [(t, m[3:].split('|')) for t, m in marks if m.startswith('pl:')]
        SFX.extend((x[0], *x[1:]) for x in s.sim.sfx)
        SFX.extend((t, 'ghost') for t, _ in s.ghost)
        SFX.extend((t, 'wind') for t, _ in s.tumble)
        for j, ck in enumerate(s.sim.checks): SFX.extend((q, 'check') for q in {s.sim.cue.get((j, sq), ck[0]) for sq in ck[2]})
        if s.plan: SFX.append((s.plan, 'whoosh'))
        SFX.extend((t, 'pop') for t, _ in s.planl)

    def danger_at(s, t):
        v = 0.
        for tt, x in s.danger:
            if tt <= t: v = lerp(v, x, clamp((t - tt) / 1.2))
        return v

    def score(s, t):
        """(text, win chance 0..1 for me, mood) from Stockfish's real evaluation"""
        ev, fake = None, False
        for n, e in enumerate(s.log):
            if n + 1 < len(s.log) and n in s.times and e['side'] == 'b' and e.get('eval') is not None and s.times[n] <= t:
                ev, fake = e['eval'], (e['san'] or '').endswith('#')       # a mate that the venom will undo
        last = s.log[-1]
        over = s.mate_t is not None and t >= s.mate_t
        if over: return 'CHECKMATE', (0. if last['side'] == 'b' else 1.), ('ok' if last['side'] == 'b' else 'bad')
        if ev is None: return '', (.5 if s.stage == 6 else .02), 'ok'
        if fake: return 'CHECKMATE?', 0., 'ok'
        if abs(ev) > 9000:
            n = 10000 - abs(ev)
            return (f'MATE IN {max(1, n)}' if ev < 0 else f'MATED IN {max(1, n)}'), float(ev > 0), ('ok' if ev < 0 else 'bad')
        return f'{ev / 100:+.1f}', .5 + .5 * math.tanh(ev / 500), ('bad' if ev > 120 else 'ok')

    def status(s, t):
        st = None
        for n in range(len(s.log)):
            if n in s.times and s.sim.stt[n] <= t: st = s.log[n]['status']
        return st

    def draw(s, c, t, dim_text=False):
        d = s.danger_at(t)
        cam = cam_at(s.cams, t)
        c.save()
        sh = s.sim.shake(t)
        apply_cam(c, cam, t, sh)
        backdrop(c, t, s.stage, d)
        hud(c, s, t, d)
        s.sim.draw(c, t)
        s.extras(c, t)
        c.restore()
        if d > 0:
            g = skia.Paint()
            g.setShader(skia.GradientShader.MakeRadial((960, 540), 1150, [0, 0, alpha(RED, .3 * d * (.75 + .25 * math.sin(t * 5)))], [0, .55, 1]))
            c.drawRect(skia.Rect.MakeWH(W, H), g)
        if s.ff.at(t) == '1':
            for k in (0, 1):
                p = skia.Path()
                x = 720 + k * 46 + 6 * math.sin(t * 8)
                p.moveTo(x, 940)
                p.lineTo(x + 44, 970)
                p.lineTo(x, 1000)
                p.close()
                c.drawPath(p, paint(INK, 12))
                c.drawPath(p, paint(WHITE))
            pop_text(c, 'FAST FORWARD', 840, 968, 54, WHITE, 9, 9, rot=0, glow=False, align='l')
        if s.g['won'] and not dim_text and s.mate_t and t >= s.mate_t: celebrate(c, t, t - s.mate_t, s.stage == 6)
        if not dim_text:
            draw_texts(c, s.text, t)
            s.draw_plan(c, t)

    def extras(s, c, t):
        for t0, f in s.his:
            col, d = COL[f[1]] if len(f) > 1 else GOLD, float(f[2]) if len(f) > 2 else 1.5
            if t0 <= t < t0 + d:
                for q in f[0].split():
                    x, y = at(q)
                    k = 1.35 - .35 * eout((t - t0) / .25)
                    bitten = False
                    for a in range(4):
                        if a == 1 and bitten: continue
                        c.save()
                        c.translate(x, y)
                        c.rotate(a * 90)
                        c.scale(k, k)
                        p = skia.Path()
                        p.moveTo(-58, -28)
                        p.lineTo(-58, -58)
                        p.lineTo(-28, -58)
                        c.drawPath(p, paint(INK, 15))
                        c.drawPath(p, paint(col, 8))
                        c.restore()
        for t0, f in s.arrows:
            a, b = f[0].split('-')
            d = float(f[2]) if len(f) > 2 else 1.2
            if t0 <= t < t0 + d:
                (x0, y0), (x1, y1) = at(a), at(b)
                L = math.hypot(x1 - x0, y1 - y0)
                ux, uy = (x1 - x0) / L, (y1 - y0) / L
                arrow(c, x0 + ux * min(58, L * .4), y0 + uy * min(58, L * .4), x1 - ux * 36, y1 - uy * 36, COL[f[1]] if len(f) > 1 else RED, (t - t0) / .3, 14)
        for t0, f in s.nos:
            d = float(f[1]) if len(f) > 1 else 2.
            for j, q in enumerate(f[0].split()):
                a = t - t0 - .14 * j
                if 0 <= a and t < t0 + d:
                    x, y = at(q)
                    b = 34 * back(a / .22, 2.5)
                    for k in (1, -1):
                        c.drawLine(x - b * k, y - b, x + b * k, y + b, paint(INK, 25))
                    for k in (1, -1):
                        c.drawLine(x - b * k, y - b, x + b * k, y + b, paint(RED, 14))
        for t0, f in s.nums:
            d = float(f[1]) if len(f) > 1 else 2.
            for j, q in enumerate(f[0].split()):
                a = t - t0 - .24 * j
                if 0 <= a and t < t0 + d:
                    x, y = at(q)
                    b = back(a / .22, 2.5)
                    c.drawCircle(x, y, 33 * b, paint(INK))
                    c.drawCircle(x, y, 27 * b, paint(GOLD))
                    if b > .6: label(c, str(j + 1), x, y + 14, 40, INK, 'title', 'c')
        for t0, f in s.tags:
            d = float(f[3]) if len(f) > 3 else 1.8
            if t0 <= t < t0 + d:
                x, y = at(f[0])
                w = text_w(f[1], 24) + 26
                b = back((t - t0) / .25)
                c.save()
                c.translate(x, y - SQ * .98 + 5 * math.sin(t * 5))
                c.scale(b, b)
                c.drawRRect(rrect(-w / 2 - 4, -20, w + 8, 38, 12), paint(INK))
                c.drawRRect(rrect(-w / 2, -16, w, 30, 9), paint(COL[f[2]] if len(f) > 2 else GRN))
                label(c, f[1], 0, 8, 24, INK, 'title', 'c')
                c.restore()
        for t0, q in s.ghost: ghost(c, t, t0, q)
        for t0, f in s.tumble: tumbleweed(c, t, t0, *f.split('-'))

    def draw_plan(s, c, t):
        if s.plan is None or not s.plan <= t < s.planend + .3: return
        a = clamp((t - s.plan) / .2) * clamp((s.planend + .3 - t) / .25)
        c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(0xFF05020A, .62 * a)))
        b = back((t - s.plan) / .3, 1.2) * lerp(.8, 1, a)
        c.save()
        c.translate(960, 540)
        c.scale(b, b)
        panel(c, -640, -270, 1280, 540, ACC[s.stage], 30, 0xF21C110B)
        pop_text(c, 'THE PLAN', 0, -165, 92, WHITE, t - s.plan - .1, 9, glow=False, rot=-1)
        for i, (tl, f) in enumerate(s.planl):
            sz = min(104, 104 * 1180 / text_w(f[0], 104))
            pop_text(c, f[0], 0, 5 + i * 148, sz, COL[f[1]] if len(f) > 1 else GRN, t - tl, 9, rot=-1)
        c.restore()


def celebrate(c, t, a, big=False):
    """gold glow and confetti for a won game"""
    k = clamp(a / .5)
    g = skia.Paint()
    g.setShader(skia.GradientShader.MakeRadial((960, 540), 1180, [0, 0, alpha(GOLD, ((.55 if big else .34) + .1 * math.sin(t * 6)) * k)], [0, .5, 1]))
    c.drawRect(skia.Rect.MakeWH(W, H), g)
    rnd = random.Random(9)
    if big:   # gold rays behind the confetti
        for j in range(14):
            an = math.radians(j * 360 / 14 + t * 16)
            p = skia.Path()
            p.moveTo(960, 420)
            for dq in (-.07, .07): p.lineTo(960 + 1500 * math.cos(an + dq), 420 + 1500 * math.sin(an + dq))
            p.close()
            c.drawPath(p, paint(alpha(GOLD, .13 * k)))
    for i in range(380 if big else 150):
        x, sp, dl = rnd.uniform(-40, W + 40), rnd.uniform(420, 900), rnd.uniform(0, 1.3) + (1.5 if big and i >= 190 else 0)
        w, h, rs, col = rnd.uniform(10, 22), rnd.uniform(7, 13), rnd.uniform(-420, 420), (ACC[1 + i % 6] if not big or i % 4 == 0 else (GOLD, 0xFFFFE08A, 0xFFE8A21A)[i % 3])
        y = -40 + (a - dl) * sp
        if a < dl or y > H + 40: continue
        c.save()
        c.translate(x + 34 * math.sin(a * 3 + i), y)
        c.rotate(a * rs)
        c.scale(1, abs(math.cos(a * 5 + i)) * .8 + .2)
        c.drawRect(skia.Rect.MakeXYWH(-w / 2 - 2, -h / 2 - 2, w + 4, h + 4), paint(INK))
        c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), paint(col))
        c.restore()


def ghost(c, t, t0, q):
    if not 0 <= t - t0 < 1.8: return
    q, *who = q.split('|')
    a = t - t0
    gx, gy = at(q)
    gy += 30 - 70 * eout(a / 1.8)
    k, al = back(a / .3, 1.8), clamp((1.8 - a) / .4)
    c.save()
    c.translate(gx + 9 * math.sin(t * 4), gy)
    c.scale(k, k)
    for sx in (-1, 1):
        c.save()
        c.scale(sx, 1)
        c.rotate(-16 + 16 * math.sin(t * 16))
        for j in range(3):
            c.drawOval(skia.Rect.MakeXYWH(20, -34 + j * 15, 74 - j * 17, 24), paint(alpha(INK, al), 7))
            c.drawOval(skia.Rect.MakeXYWH(20, -34 + j * 15, 74 - j * 17, 24), paint(alpha(WHITE, al)))
        c.restore()
    if who: draw_bug(c, who[0], 0, 55, SQ * HGT.get(who[0], 1.05), t)
    else: draw_std(c, 'p', 0, 55, SQ, 1., .95 * al)
    if who: c.translate(0, -8)
    c.drawOval(skia.Rect.MakeXYWH(-30, -88, 60, 19), paint(alpha(INK, al), 14))
    c.drawOval(skia.Rect.MakeXYWH(-30, -88, 60, 19), paint(alpha(GOLD, al), 7))
    c.restore()


def tumbleweed(c, t, t0, a, b, d=2.2):
    k = (t - t0) / d
    if not 0 <= k < 1: return
    (xa, ya), (xb, _) = at(a), at(b)
    wx, wy = lerp(xa, xb, k), ya + 78 - abs(math.sin((t - t0) * 6.5)) * 34
    c.drawOval(skia.Rect.MakeXYWH(wx - 24, ya + 94, 48, 10), paint(0x50000000, 0, 3))
    c.save()
    c.translate(wx, wy)
    c.rotate((t - t0) * 330)
    r = random.Random(4)
    for _ in range(13):
        c.save()
        c.rotate(r.uniform(0, 360))
        o = skia.Rect.MakeXYWH(-27, -27 * r.uniform(.35, 1), 54, 54 * r.uniform(.4, .95))
        c.drawOval(o, paint(0xFF4A2F14, 5))
        c.drawOval(o, paint(0xFFC08A45, 2.4))
        c.restore()
    c.restore()


# ------------------------------------------------------------------ side panels
def alive_count(sim, kind, t):
    return sum(1 for u in sim.u.values() if u.born <= t and (u.died is None or t < u.died[0]) and u.kind(t) == kind)


def turn_icon(c, x, y, r, p, t, glow=0.):
    """one countdown icon of the power turn; p 0 = far away ... 1 = the power turn. Style: theme.POWER_TURN['icon']"""
    style = PT.get('icon', 'eclipse')
    if glow > 0: glow_circle(c, x, y, r * 2.4, GLOW, glow)
    c.drawCircle(x, y, r + 4, paint(INK))
    if style == 'phase':                       # a moon that fills up: new (dark) ... full (bright)
        c.drawCircle(x, y, r, paint(0xFF1A1830))
        c.save()
        c.clipPath(skia.Path.Circle(x, y, r), doAntiAlias=True)
        c.drawCircle(x, y, r, paint(mix(0xFF4A4660, 0xFFFFF3C4, .35 + .65 * p)))
        if p < 1: c.drawCircle(x - r * 2.1 * p, y, r * 1.02, paint(0xFF1A1830))
        for dx, dy, rr in ((-.3, -.25, .2), (.25, .2, .16), (.3, -.35, .1), (-.15, .4, .12)):
            c.drawCircle(x + dx * r, y + dy * r, rr * r, paint(alpha(0xFF8C8470, .35 * p)))
        c.restore()
        if p >= 1: c.drawCircle(x, y, r, paint(GLOW_L, max(3, r * .1)))
    elif style == 'storm':                     # a dark cloud whose lightning bolt lights up
        c.drawCircle(x, y, r, paint(0xFF20222E))
        bolt = skia.Path()
        for i, (bx, by) in enumerate(((.15, -.75), (-.35, .08), (.02, .08), (-.18, .75), (.4, -.15), (.04, -.15))):
            (bolt.lineTo if i else bolt.moveTo)(x + bx * r, y + by * r)
        bolt.close()
        c.drawPath(bolt, paint(mix(0xFF3A3C4C, GLOW_L, p)))
        if p >= 1: c.drawPath(bolt, paint(WHITE, 3))
    elif style == 'orb':                       # a ring that fills with the glow colour
        c.drawCircle(x, y, r, paint(0xFF15121E))
        c.drawCircle(x, y, r * .62, paint(alpha(GLOW, .25 + .75 * p)))
        c.drawArc(skia.Rect.MakeXYWH(x - r * .84, y - r * .84, r * 1.68, r * 1.68), -90, 360 * p, False, paint(GLOW_L, r * .2))
    else:                                      # 'eclipse': the light goes out, phase 1 = total eclipse with a corona
        c.drawCircle(x, y, r, paint(0xFFFFE9A8))
        c.save()
        c.clipPath(skia.Path.Circle(x, y, r), doAntiAlias=True)
        c.drawCircle(x + r * 2.1 * (1 - p), y, r * 1.02, paint(0xFF0A0812))
        c.restore()
        if p >= 1:
            c.drawCircle(x, y, r, paint(GLOW_L, max(3, r * .1)))
            for j in range(2): c.drawCircle(x + (j * 2 - 1) * r * .32, y - r * .08, r * .13, paint(GLOW_L))


def turn_meter(c, sim, st, t, x, y, cycle, stage):
    """the countdown: which of the next moves is the power turn"""
    nk = sim.night(t)
    n = st['n'] if st else 0
    full_now = nk > .5
    label(c, PT['meter2'] if cycle == 2 else PT['meter'], x, y + 4, 28, GLOW, 'black', 'c')
    k = n % cycle                      # moves since the last power turn
    left = cycle - k                   # my moves until the next one (1 = the next move)
    for i in range(cycle):
        cx = x + (i - (cycle - 1) / 2) * 104
        is_full = i == cycle - 1
        turn_icon(c, cx, y + 76, 38, 1. if is_full and (full_now or k == cycle - 1) else (.5 if i < k else .18), t,
                  (.55 + .25 * math.sin(t * 6)) if is_full and full_now else 0)
        if is_full:
            c.drawCircle(cx, y + 76, 44, paint(alpha(GLOW, .9), 4))
    if full_now: txt, col = PT['now'], GLOW
    elif left == 1: txt, col = PT['next'], 0xFFFFB020
    else: txt, col = PT['soon'].format(n=left), 0xFFD9BBA0
    if full_now: pop_text(c, txt, x, y + 168, 34, col, 9, 9, rot=0, glow=False)
    else: label(c, txt, x, y + 176, min(32, 32 * 360 / text_w(txt, 32)), col, 'title', 'c')


def hud(c, G, t, danger=0.):
    """G: a Game, or a Demo (same fields, no score)"""
    sim, stage = G.sim, G.stage
    acc = ACC[stage]
    bc = mix(mix(TH.PANEL, acc, .3), 0xFF8E2030, danger)
    game = isinstance(G, Game)
    st = G.status(t)
    panel(c, 36, 40, 374, 1000, bc)
    if stage < 6:
        kind = MKIND[stage]
        stamp(c, f'STAGE {stage}', 223, 100, 46, acc, 9, -3)
        nm = THE[stage]
        label(c, nm, 223, 186, min(48, 48 * 330 / text_w(nm, 48)), WHITE, 'title', 'c')
        glow_circle(c, 223, 380, 220, acc, .42 + .08 * math.sin(t * 3))
        dead = game and alive_count(sim, kind, t) == 0 and t > 1
        draw_bug(c, kind, 223, 572, ARTH[stage], t, 2)
        if dead:
            for k in (-1, 1):
                c.drawLine(223 - 110 * k, 270, 223 + 110 * k, 530, paint(INK, 34))
                c.drawLine(223 - 110 * k, 270, 223 + 110 * k, 530, paint(RED, 20))
        label(c, POWER[stage] + ': ' + RULE[stage], 223, 618, min(26, 26 * 340 / text_w(POWER[stage] + ': ' + RULE[stage], 26, 'black')), mix(acc, WHITE, .4), 'black', 'c')
        ttl = SHORT[stage] + (' LEFT' if stage < 5 else ' ALIVE?')
        n = alive_count(sim, kind, t)
        ch = [u.died[0] for u in sim.u.values() if u.died and u.kinds[0][1] == kind and u.died[0] <= t]
        label(c, ttl, 223, 682, min(25, 25 * 330 / text_w(ttl, 25, 'black')), 0xFFD9BBA0, 'black', 'c')
        k = 1 + .5 * max(0, 1 - (t - max(ch, default=-9)) / .35)
        c.save()
        c.translate(223, 750)
        c.scale(k, k)
        if stage == 5:
            turned = sum(1 for u in sim.alive(t) if u.kinds[0][1] is None and u.kind(t) in MON_KINDS and u.sym(t).isupper())
            label(c, ('YES' if n else 'NO'), 0, 28, 92, GRN if n else RED, 'title', 'c')
        else: label(c, str(n), 0, 28, 92, RED if n == 0 else (0xFFFFFFFF if k < 1.05 else GOLD), 'title', 'c')
        c.restore()
        if stage == 5:
            label(c, TH.TURNED, 223, 822, min(23, 23 * 340 / text_w(TH.TURNED, 23, 'black')), 0xFFD9BBA0, 'black', 'c')
            gone = [(u.syms[0][1], [tt for tt, s_ in u.syms if s_.isupper()][0]) for u in sim.u.values() if u.syms[0][1].islower() and any(s_.isupper() and tt <= t for tt, s_ in u.syms)]
            icons(c, gone, t, 223, 862, 4, 70, cross=False)
        else:
            gone = kills(sim, t, stage)
            label(c, TH.EATEN, 223, 822, min(25, 25 * 340 / text_w(TH.EATEN, 25, 'black')), 0xFFD9BBA0, 'black', 'c')
            icons(c, gone, t, 223, 862, 5 if len(gone) > 4 else 4, 58 if len(gone) > 4 else 70)
        for i in range(5):
            x = 223 + (i - 2) * 64
            on = i + 1 == stage
            c.drawCircle(x, 1004, 22, paint(ACC[i + 1] if on else (mix(ACC[i + 1], 0xFF1A1022, .72) if i + 1 < stage else 0xFF2E1D24)))
            c.drawCircle(x, 1004, 22, paint(WHITE if on else 0xFF6B4A54, 3))
            label(c, str(i + 1), x, 1012, 23, WHITE if on else 0xFFAE927C, 'black', 'c')
    elif not game:
        stamp(c, 'FINAL', 223, 100, 46, GOLD, 9, -3)
        label(c, WK['pawns'], 223, 186, min(46, 46 * 340 / text_w(WK['pawns'], 46)), WCOL, 'title', 'c')
        glow_circle(c, 223, 420, 240, WCOL, .35 + .08 * math.sin(t * 3))
        draw_bug(c, 'silver', 223, 600, 300, t, 3)
        label(c, WK['panel'], 223, 680, min(27, 27 * 340 / text_w(WK['panel'], 27, 'black')), WCOL_L, 'black', 'c')
        label(c, WK['panel2'], 223, 730, min(27, 27 * 340 / text_w(WK['panel2'], 27, 'black')), 0xFFD9BBA0, 'black', 'c')
    else:
        stamp(c, 'FINAL', 223, 96, 46, GOLD, 9, -3)
        label(c, TX['the_army'], 223, 176, min(38, 38 * 340 / text_w(TX['the_army'], 38)), WHITE, 'title', 'c')
        for i in range(1, 6):
            y = 208 + (i - 1) * 134
            kind = MKIND[i]
            n = alive_count(sim, kind, t)
            hit = max([u.died[0] for u in sim.u.values() if u.died and u.kinds[0][1] == kind and u.died[0] <= t], default=-9)
            fl = max(0, 1 - (t - hit) / .5)
            c.drawRRect(rrect(54, y, 338, 122, 16), paint(mix(0xFF221A2A if n else 0xFF2A1018, RED, .6 * fl)))
            c.drawRRect(rrect(54, y, 338, 122, 16), paint(mix(ACC[i], 0xFF20142C, .35) if n else RED, 3))
            c.save()
            c.clipRRect(rrect(56, y + 2, 112, 118, 14), doAntiAlias=True)
            draw_bug(c, kind, 112, y + 114, 104, t, i)
            c.restore()
            nm = SHORT[i]
            label(c, nm, 176, y + 50, min(30, 30 * 205 / text_w(nm, 30)), WHITE if n else 0xFF9A7080, 'title')
            label(c, f'x{n}' if n else 'DEAD', 176, y + 100, 38, ACC[i] if n else RED, 'title')
        label(c, TX['we_lost'], 138, 914, min(23, 23 * 160 / text_w(TX['we_lost'], 23, 'black')), 0xFFD9BBA0, 'black', 'c')
        label(c, TX['gone'], 306, 914, min(23, 23 * 160 / text_w(TX['gone'], 23, 'black')), 0xFFD9BBA0, 'black', 'c')
        lost = sum(1 for u in sim.u.values() if u.kinds[0][1] in MON_KINDS and u.died and u.died[0] <= t)
        won = len(kills(sim, t, 6))
        label(c, str(lost), 138, 1000, 84, RED if lost else 0xFF7A6252, 'title', 'c')
        label(c, str(won), 306, 1000, 84, GRN if won else 0xFF7A6252, 'title', 'c')
    # evaluation bar
    txt, frac, mood = G.score(t) if game else ('', .5, 'ok')
    c.drawRRect(rrect(428, 40, 20, 1000, 6), paint(0xFF1E1A22))
    if game:
        frac = G.bar(t)
        if frac > .003: c.drawRRect(rrect(428, 1040 - 1000 * frac, 20, 1000 * frac, 6), paint(0xFFF2F0F4))
    th = (G.sf.at(t, 'easy game.') if game else 'all normal.')
    if th.startswith('!'): th, mood = th[1:], 'bad'
    panel(c, 1500, 40, 384, 100, bc)
    avatar_fish(c, 1514, 52, 76, t, mood=mood)
    label(c, getattr(TH, 'SF_NAME', 'STOCKFISH 18'), 1606, 88, 32, WHITE, 'title')
    label(c, 'chess engine', 1606, 120, 22, 0xFFD9BBA0, 'bold')
    panel(c, 1500, 158, 384, 506, bc)
    label(c, 'WHAT STOCKFISH SEES', 1692, 198, 25, 0xFF8FE3D0, 'black', 'c')
    mini_board(c, sim.board_at(t), 1528, 216, 41)
    if txt: label(c, txt, 1528, 598, 30, WHITE, 'black')
    else: label(c, 'score', 1528, 598, 24, 0xFFD9BBA0, 'bold')
    for tp in (G.pulse if game else []):
        if 0 <= t - tp < 1.9:
            c.drawRRect(rrect(1514, 562, 356, 48, 14), paint(alpha(GOLD, .55 + .4 * math.sin((t - tp) * 11)), 6))
    label(c, th, 1528, 642, min(27, 27 * 330 / text_w(th, 27, 'bold')), 0xFF62F0A0 if mood == 'ok' else 0xFFFF8A94, 'bold')
    nk = sim.night(t)
    panel(c, 1500, 682, 384, 240, mix(bc, GLOW, .35 * nk))
    cycle = rules.FAST.get(stage, rules.CYCLE)
    turn_meter(c, sim, st, t, 1692, 716, cycle, stage)
    panel(c, 1500, 940, 384, 100, bc)
    if stage == 6:
        nsv = sum(1 for u in sim.alive(t) if u.kind(t) == 'silver')
        draw_bug(c, 'silver', 1556, 1030, 80, t, 5)
        label(c, WK['pawns'], 1606, 988, min(30, 30 * 270 / text_w(WK['pawns'], 30)), WHITE, 'title')
        label(c, WK['left'].format(n=nsv), 1606, 1020, 22, WCOL_L, 'bold')
    else:
        avatar_host(c, 1514, 952, 76)
        label(c, TH.HOST['name'], 1606, 988, min(32, 32 * 270 / text_w(TH.HOST['name'], 32)), WHITE, 'title')
        label(c, TH.HOST['line'], 1606, 1020, 22, 0xFFD9BBA0, 'bold')


def game_bar(self, t):
    """win chance bar that glides between Stockfish's evaluations"""
    out = 0.
    for k in range(6): out += self.score(t - k * .08)[1]
    return out / 6


Game.bar = game_bar


def kills(sim, t, stage):
    """[(symbol, time)] of Stockfish pieces this stage's monsters have eaten"""
    out = []
    kind_of = lambda i: sim.u[i].kinds[0][1] if i in sim.u else None
    want = MKIND.get(stage)
    for u in sim.u.values():
        s0 = u.syms[0][1]
        if not s0.islower(): continue
        turned = [tt for tt, sy in u.syms[1:] if sy.isupper()]
        if turned:                                   # turned by the queen monster: counts once, when it turned
            if stage >= 5 and turned[0] <= t: out.append((s0.lower(), turned[0]))
            continue
        if u.died and u.died[0] <= t:
            k = kind_of(u.by)
            if stage >= 5 or k == want: out.append((u.sym(u.died[0]).lower(), u.died[0]))
    return sorted(out, key=lambda a: a[1])


def icons(c, lst, t, cx, y, per, sz, cross=True):
    if not lst: label(c, 'nothing yet', cx, y + 22, 24, 0xFF7A6252, 'bold', 'c')
    for i, (sy, td) in enumerate(lst[-2 * per:]):
        a = back((t - td - .3) / .3)
        if t <= td + .3: continue
        row, col = divmod(i, per)
        n = min(per, len(lst[-2 * per:]) - row * per)
        x = cx + (col - (n - 1) / 2) * (sz + 8)
        c.save()
        c.translate(x, y + sz * .3 + row * (sz + 6))
        c.scale(a, a)
        c.drawRRect(rrect(-sz / 2, -sz / 2, sz, sz, sz * .18), paint(0xFFECEBD2))
        draw_std(c, sy, 0, sz * .41, sz * .8)
        q = sz * .17
        if cross:
            for k in (-1, 1): c.drawLine(sz * .3 - q * k, sz * .3 - q, sz * .3 + q * k, sz * .3 + q, paint(RED, sz * .09))
        c.restore()


# ------------------------------------------------------------------ power explanations
def demo_state(d):
    """the start position of one short example (also used by check_demos.py)"""
    st = rules.State()
    st.b = chess.Board(d['fen'])
    st.silver = d.get('silver', False)
    st.n = d.get('n', 2)
    st.cycle = d.get('cycle', rules.CYCLE)
    for i, (sq, p) in enumerate(sorted(st.b.piece_map().items())):
        k = d['kinds'].get(chess.square_name(sq))
        if st.silver and not p.color and p.piece_type == chess.PAWN: k = 'silver'
        st.units[sq] = rules.Unit(i, k)
    st.next_id = len(st.units)
    for q, n in d.get('stuck', {}).items(): st.units[S(q)].stuck = n
    return st


class Demo:
    """short rule examples, played with the real rules"""
    def __init__(s, stage):
        s.stage, s.sid = stage, f'pow{stage}'
        s.parts = []
        for d in SC.DEMOS[stage]:
            st = demo_state(d)
            t0 = K(s.sid, d['at']) - d.get('lead', .35)
            v = VSim.from_state(st, stage, born=t0)
            v.demo = True
            prev = t0
            for name, who, act, *opt in d['steps']:
                o = dict(opt[0]) if opt else {}
                t = K(s.sid, name) + o.pop('off', 0)
                dur = o.pop('dur', None)
                cue = {k: [K(s.sid, q) for q in val] for k, val in o.items()}
                if who == 'w':
                    assert act in st.options(), ('not allowed in this demo', stage, act, st.b.fen())
                    e = st.white(act)
                else:
                    m = chess.Move.from_uci(act)
                    assert m in st.black_moves(), ('Stockfish cannot play this', stage, act, st.b.fen())
                    e = st.black(m)
                assert e, ('illegal result', stage, act)
                if t < prev - .02: WARN.append(f'{s.sid}: demo step {name} at {t:.2f} starts before the last one ends at {prev:.2f}')
                end = v.step(e, t, cue, dur)
                prev = max(t + MV, end - .5)
            s.parts.append((t0, v))
            SFX.append((t0, 'appear'))
            SFX.extend((x[0], *x[1:]) for x in v.sfx)
        cams = [(-9, 960, 540, 1.)]
        for t, m in MARKS.get(s.sid, []):
            if m.startswith('z:'):
                a = m[2:].split(',')
                if a[0] == 'full': cams.append((t, 960, 540, 1., .6))
                else: cams.append((t, *centre(a[0]), float(a[1]) if len(a) > 1 else 1.6, float(a[2]) if len(a) > 2 else .6))
        s.cams = [(k[0], *hold_in(*k[1:4]), *k[4:]) for k in cams]
        s.text = parse_text(s.sid)
        pick = lambda key: [(t, m[len(key):].split('|')) for t, m in MARKS.get(s.sid, []) if m.startswith(key)]
        s.his, s.arrows, s.tags, s.nos, s.nums, s.ghost, s.tumble = pick('hi:'), pick('ar:'), pick('tag:'), pick('no:'), pick('num:'), [], []

    @property
    def sim(s): return s.cur

    def status(s, t):
        st = None
        for x, q in zip(s.cur.steps, s.cur.stt):
            if q <= t: st = x[3]['status']
        return st

    def draw(s, c, t):
        s.cur = s.parts[0][1]
        for t0, v in s.parts:
            if t >= t0: s.cur = v
        c.save()
        apply_cam(c, cam_at(s.cams, t), t, s.cur.shake(t))
        backdrop(c, t, s.stage)
        hud(c, s, t)
        s.cur.draw(c, t, king_red=False)
        Game.extras(s, c, t)
        c.restore()
        draw_texts(c, s.text, t)


# ------------------------------------------------------------------ other scenes
def rim_art(c, kind, x, yb, h, glow, body, acc=VIO, blur=12, eyes=0.):
    """a monster as a dark shape with a coloured rim; body 0 = dark, 1 = fully lit; eyes 0..1 = eyes glow in the dark"""
    im = big_image(kind)
    r = skia.Rect.MakeXYWH(x - .75 * h, yb - 1.1 * h, 1.5 * h, 1.12 * h)
    g = skia.Paint()
    g.setColorFilter(skia.ColorFilters.Blend(alpha(acc, glow), skia.BlendMode.kSrcIn))
    g.setImageFilter(skia.ImageFilters.Blur(blur, blur))
    c.drawImageRect(im, r, SMP, g)
    c.drawImageRect(im, r, SMP)
    if body < 1:
        p = skia.Paint()
        p.setColorFilter(skia.ColorFilters.Blend(alpha(0xFF0F0805, 1 - body), skia.BlendMode.kSrcIn))
        c.drawImageRect(im, r, SMP, p)
    if eyes > 0:
        k = h / (1060 - M.TOPS[kind])
        c.save()
        c.translate(x, yb)
        c.scale(k, k)
        c.translate(-500, -1060)
        for ex, ey, er in M.EYES[kind]: artkit.eye(c, ex, ey, er * back(eyes, 2), (.2 if ex < 500 else -.2, .2), .4, 1 if ex < 500 else -1)
        c.restore()


def dark_floor(c, t, acc=VIO, hz=640, warm=.6):
    """a dark room with a chessboard floor"""
    c.drawRect(skia.Rect.MakeWH(W, H), artkit.rad(960, hz - 120, 1250, [mix(0xFF120807, acc, .3 * warm), 0xFF160B0A, 0xFF060304], [0, .55, 1]))
    rows, by = 7, H + 160

    def pt(u, v):
        k = v ** 1.9
        return lerp(lerp(260, -1500, k), lerp(W - 260, W + 1500, k), u / 10), lerp(hz, by, k)
    for r in range(rows):
        for q in range(10):
            p = skia.Path()
            for i, (u, v) in enumerate(((q, r / rows), (q + 1, r / rows), (q + 1, (r + 1) / rows), (q, (r + 1) / rows))): (p.lineTo if i else p.moveTo)(*pt(u, v))
            p.close()
            c.drawPath(p, paint(0xFFB5AE94 if (r + q) % 2 else 0xFF47633B))
    g = skia.Paint()
    g.setShader(skia.GradientShader.MakeLinear([(0, hz), (0, H)], [0xF2080405, 0x5A080405]))
    c.drawRect(skia.Rect.MakeLTRB(0, hz - 2, W, H), g)
    glow_circle(c, 960, 900, 900, acc, .26 * warm)
    rnd = random.Random(3)
    for i in range(46):
        x, y = rnd.uniform(0, W), (rnd.uniform(0, H) - t * rnd.uniform(6, 22)) % H
        c.drawCircle(x + 14 * math.sin(t * .7 + i), y, rnd.uniform(1.5, 4.5), paint(alpha(0xFFFFD9A8, rnd.uniform(.1, .4))))


def shade_at(c, x, y, w): c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - w * .07, w, w * .16), paint(0x90000000, 0, 10))


def chess_box(c, x, y, open_, t, shake=0.):
    """the wooden chess box; (x, y) = bottom centre, open_ 0..1"""
    W_, H_ = 860, 330
    sx = math.sin(t * 61) * 9 * shake
    c.save()
    c.translate(x + sx, y)
    c.rotate(math.sin(t * 53) * .8 * shake)
    shade_at(c, 0, 4, W_ * 1.15)
    wood = [0xFFB9713A, 0xFF8A4A22, 0xFF512812]
    if open_ > 0:                                   # the lid swings up behind the box
        lid = skia.Path()
        k = eout(open_)
        top = -H_ - 30 - 300 * k
        lid.addPoly([skia.Point(*q) for q in ((-W_ / 2 + 8, -H_), (W_ / 2 - 8, -H_), (W_ / 2 - 60 * k, top), (-W_ / 2 + 60 * k, top))], True)
        artkit.solid(c, lid, [0xFF6B3518, 0xFF45200E, 0xFF2A1208], 10, (0, 0), False)
        artkit.halo(c, 0, -H_ - 60, 760, .7 * k, GLOW)
        c.drawPath(lid, paint(INK, 18))
        c.drawPath(lid, artkit.lin((0, top), (0, -H_), [0xFF1E0D08, 0xFF0A0405, 0xFF2A0F06]))
    front = artkit.box(-W_ / 2, -H_, W_, H_, 22)
    return front, wood, W_, H_


def draw_box(c, x, y, open_, t, shake=0., inside=None):
    front, wood, W_, H_ = chess_box(c, x, y, open_, t, shake)
    if inside: inside(c, W_, H_)
    if open_ <= 0:
        gap = .5 + .5 * math.sin(t * 9)
        artkit.halo(c, 0, -H_, 420, (.35 + .35 * gap) * min(1, .4 + shake), GLOW)
        artkit.solid(c, artkit.box(-W_ / 2 - 12, -H_ - 74 - 12 * shake * gap, W_ + 24, 78, 18), [0xFFC98246, 0xFF9A5628, 0xFF5E3017], 11, (0, -14))
    artkit.solid(c, front, wood, 12, (-26, -16))
    for i in range(12):
        for j in range(2):
            if (i + j) % 2 == 0: c.drawRect(skia.Rect.MakeXYWH(-W_ / 2 + 58 + i * 62, -H_ + 96 + j * 62, 62, 62), paint(0x66FFE2B0))
    c.drawRect(skia.Rect.MakeXYWH(-W_ / 2 + 58, -H_ + 96, 744, 124), paint(0xFF3A1B0C, 7))
    artkit.solid(c, artkit.box(-38, -H_ - 18, 76, 88, 14), [0xFFFFE08A, 0xFFE0A52A, 0xFF9A6A12], 8, (-6, -6))
    c.drawCircle(0, -H_ + 30, 10, paint(INK))
    rnd = random.Random(6)
    for i in range(int(7 * min(1, shake + open_))):
        sx, sy = rnd.uniform(-380, 300), rnd.uniform(-H_ + 30, -60)
        for k in range(3): c.drawLine(sx + k * 15, sy, sx + 36 + k * 15, sy + 58, paint(0xFF2A1208, 5))
    c.restore()


def big_crumbs(c, x, y, age, seed, n=3):
    c.save()
    c.translate(x, y)
    c.scale(2.6, 2.6)
    for k in range(n): crumbs(c, 0, 0, age - .03 * k, seed + k)
    c.restore()



def night_sky(c, t, orb=(1480, 230, 150), rise=1., dark=0., land=True):
    """the sky of theme.SKY: stars, one big orb at (x, y, r) rising with rise 0..1, a horizon; dark 0..1 = extra dark"""
    sk = TH.SKY
    rnd = random.Random(21)
    for i in range(sk.get('stars', 130)):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 640)
        c.drawCircle(x, y, rnd.uniform(.8, 3), paint(alpha(WHITE, .2 + .55 * abs(math.sin(t * rnd.uniform(.4, 1.6) + i)))))
    mx, my, mr = orb
    my = lerp(900, my, eout(rise))
    dim = 1 - .7 * dark
    style, oc, og, orim = sk.get('orb', 'crater'), sk.get('orb_col', 0xFFF4EED8), sk.get('orb_glow', 0xFFFFF3C4), sk.get('orb_rim', WHITE)
    if style != 'none':
        glow_circle(c, mx, my, mr * (3.2 if style == 'sun' else 2.4), og, (.6 if style == 'sun' else .45) * dim)
    if style == 'sun':
        for j in range(12):
            an = math.radians(j * 30 + t * 6)
            c.drawLine(mx + math.cos(an) * mr * 1.15, my + math.sin(an) * mr * 1.15, mx + math.cos(an) * mr * 1.55,
                       my + math.sin(an) * mr * 1.55, paint(alpha(oc, .7 * dim), mr * .12))
        c.drawCircle(mx, my, mr, paint(mix(0xFF0B0A14, oc, dim)))
        c.drawCircle(mx - mr * .2, my - mr * .2, mr * .6, paint(alpha(WHITE, .35 * dim)))
    elif style == 'ringed':
        ring = skia.Rect.MakeXYWH(mx - mr * 1.9, my - mr * .45, mr * 3.8, mr * .9)
        c.save(); c.rotate(-14, mx, my)
        c.drawArc(ring, 180, 180, False, paint(alpha(orim, .8 * dim), mr * .13))
        c.restore()
        c.drawCircle(mx, my, mr, paint(mix(0xFF0B0A14, oc, dim)))
        c.save(); c.clipPath(skia.Path.Circle(mx, my, mr), doAntiAlias=True)
        for j in range(4): c.drawRect(skia.Rect.MakeXYWH(mx - mr, my - mr * .7 + j * mr * .38, mr * 2, mr * .14), paint(alpha(WHITE, .14 * dim)))
        c.drawCircle(mx + mr * .75, my + mr * .2, mr * 1.05, paint(alpha(0xFF05040A, .6)))
        c.restore()
        c.save(); c.rotate(-14, mx, my)
        c.drawArc(ring, 0, 180, False, paint(alpha(orim, .9 * dim), mr * .13))
        c.restore()
    elif style == 'planet':
        c.drawCircle(mx, my, mr, paint(mix(0xFF0B0A14, oc, dim)))
        c.save(); c.clipPath(skia.Path.Circle(mx, my, mr), doAntiAlias=True)
        for dx, dy, rr, col in ((-.35, -.2, .35, 0xFF3E9A4A), (.3, .25, .28, 0xFF4FA650), (.1, -.55, .2, 0xFFE8F0FF), (-.2, .45, .22, 0xFFE8F0FF), (.55, -.2, .15, 0xFF3E9A4A)):
            c.drawCircle(mx + dx * mr, my + dy * mr, rr * mr, paint(alpha(col, .8 * dim)))
        c.drawCircle(mx + mr * .75, my + mr * .2, mr * 1.05, paint(alpha(0xFF05040A, .78)))       # its night side
        c.restore()
        c.drawCircle(mx, my, mr, paint(alpha(orim, .5 * dim), 3))
    elif style == 'crater':
        c.drawCircle(mx, my, mr, paint(mix(0xFF0B0A14, oc, dim)))
        c.save(); c.clipPath(skia.Path.Circle(mx, my, mr), doAntiAlias=True)
        for dx, dy, rr in ((-.35, -.25, .22), (.3, .15, .3), (.05, -.55, .12), (-.25, .45, .17), (.55, -.35, .1), (-.6, .1, .12)):
            c.drawCircle(mx + dx * mr, my + dy * mr, rr * mr, paint(alpha(mix(oc, 0xFF5A5040, .45), .7 * dim)))
            c.drawCircle(mx + dx * mr - rr * mr * .15, my + dy * mr - rr * mr * .15, rr * mr * .8, paint(alpha(mix(oc, WHITE, .3), .35 * dim)))
        c.restore()
        c.drawCircle(mx, my, mr, paint(alpha(orim, .5 * dim), 3))
    if dark > 0: c.drawRect(skia.Rect.MakeWH(W, 700), paint(alpha(sk.get('dark', 0xFF0A0614), .35 * dark)))
    st = sk.get('land', 'hills')
    if not land or st == 'none': return
    r2 = random.Random(5)
    p = skia.Path()
    p.moveTo(-20, 660)
    x = -20
    if st == 'trees':                          # pine forest silhouette
        while x < W + 40:
            w, h = r2.uniform(50, 110), r2.uniform(90, 230)
            p.lineTo(x, 660 - h * .25)
            for q in range(3):
                p.lineTo(x + w * (.18 + .1 * q), 660 - h * (.35 + .2 * q))
                p.lineTo(x + w * (.12 + .1 * q), 660 - h * (.35 + .2 * q))
            p.lineTo(x + w * .5, 660 - h)
            for q in range(2, -1, -1):
                p.lineTo(x + w * (.88 - .1 * q), 660 - h * (.35 + .2 * q))
                p.lineTo(x + w * (.82 - .1 * q), 660 - h * (.35 + .2 * q))
            p.lineTo(x + w, 660 - h * .25)
            x += w * r2.uniform(.7, 1.)
    elif st == 'city':                         # city blocks
        wins = []
        while x < W + 40:
            w, h = r2.uniform(70, 170), r2.uniform(60, 260)
            p.lineTo(x, 660 - h)
            p.lineTo(x + w, 660 - h)
            wins += [(x + 14 + i * 26, 660 - h + 18 + j * 34) for i in range(int((w - 20) // 26)) for j in range(int((h - 30) // 34)) if r2.random() < .3]
            x += w
    elif st == 'spikes':                       # sharp rocks
        while x < W + 40:
            w = r2.uniform(40, 130)
            p.lineTo(x + w * .5, 660 - r2.uniform(60, 220))
            p.lineTo(x + w, 660 - r2.uniform(0, 30))
            x += w
    else:                                      # 'craters' (bumpy), 'hills' (round), 'dunes' (long and low)
        lo, hi = dict(craters=(30, 120), hills=(60, 170), dunes=(20, 70)).get(st, (30, 120))
        wl, wh = (140, 320) if st != 'dunes' else (300, 520)
        while x < W + 40:
            w, h = r2.uniform(wl, wh), r2.uniform(lo, hi)
            if st == 'craters':
                p.quadTo(x + w * .3, 660 - h, x + w * .5, 660 - h * .8)
                p.quadTo(x + w * .7, 660 - h * .6, x + w, 660 - r2.uniform(0, 30))
            else: p.quadTo(x + w * .5, 660 - h * 1.6, x + w, 660 - r2.uniform(0, 20))
            x += w
    p.lineTo(W + 40, 720)
    p.lineTo(-20, 720)
    p.close()
    c.drawPath(p, paint(sk.get('land_col', 0xFF15161F)))
    c.drawPath(p, paint(alpha(sk.get('land_rim', 0xFF8A90A0), .45), 3))
    if st == 'city':
        for wx, wy in wins: c.drawRect(skia.Rect.MakeXYWH(wx, wy, 10, 14), paint(alpha(GLOW_L, .5)))



def scared_prey(c, sym, x, yb, w, t, frozen=0.):
    """a big black piece, shaking, wide eyes; frozen 0..1 adds frost"""
    shx = math.sin(t * 60) * (3 + 6 * frozen)
    shade_at(c, x, yb, w * .95)
    draw_std(c, sym, x + shx, yb, w)
    scared_face(c, sym, x + shx, yb, w, t, 1)
    if frozen > 0:
        g = skia.Paint(ColorFilter=skia.ColorFilters.Blend(alpha(ICE, .35 * frozen), skia.BlendMode.kSrcATop))
        r = random.Random(int(x))
        for j in range(9):
            a = r.uniform(0, math.tau)
            c.drawCircle(x + math.cos(a) * w * .38, yb - w * .55 + math.sin(a) * w * .42, w * .03 * frozen, paint(ICE_L))


def bite_marks(c, x, y, s, a):
    """teeth snapping shut on (x, y)"""
    if not 0 <= a < .7: return
    for sd in (-1, 1):
        yy = y + sd * s * .5 * (1 - eout(a / .12))
        for j in range(6):
            tx = x - s * .5 + j * s * .2
            p = skia.Path()
            p.moveTo(tx - s * .09, yy)
            p.lineTo(tx + s * .09, yy)
            p.lineTo(tx, yy - sd * s * .26)
            p.close()
            c.drawPath(p, paint(alpha(INK, clamp((.7 - a) / .3)), 8))
            c.drawPath(p, paint(alpha(WHITE, clamp((.7 - a) / .3))))


def transform_flash(c, x, y, r, a):
    """the change into a monster: a burst of the glow colour"""
    if not 0 <= a < .6: return
    glow_circle(c, x, y, r * (1 + a), GLOW, (1 - a / .6) * .95)
    for j in range(10):
        an = j * math.tau / 10 + a
        c.drawLine(x + math.cos(an) * r * .3, y + math.sin(an) * r * .3, x + math.cos(an) * r * (.6 + 1.2 * a), y + math.sin(an) * r * (.6 + 1.2 * a),
                   paint(alpha(WHITE, 1 - a / .6), 8))



def glitch(c, t, a, d=.24):
    """signal-lost static between two camera feeds"""
    if not 0 <= a < d: return
    k = 1 - a / d
    rnd = random.Random(int(t * 30))
    c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(0xFF05040A, .55 * k)))
    for i in range(18):
        y, h = rnd.uniform(0, H), rnd.uniform(4, 60)
        col = (0xFFFFFFFF, 0xFF7FF4FF, 0xFFFF5AD8, 0xFF9C8CFF)[i % 4]
        c.drawRect(skia.Rect.MakeXYWH(rnd.uniform(-200, 600), y, rnd.uniform(600, 2000), h), paint(alpha(col, rnd.uniform(.1, .5) * k)))



def error_box(c, t, t0):
    """Stockfish's error window: theme.INTRO['err'] = (window title, calling..., problem, reason, (button 1, button 2))"""
    a = t - t0
    if a < 0: return
    title, calling, problem, reason, buttons = INTRO['err']
    b = back(a / .3, 1.6)
    c.save()
    c.translate(1060, 250)
    c.scale(b * 1.15, b * 1.15)
    c.rotate(-2)
    c.drawRRect(rrect(-470, -190, 940, 380, 22), paint(INK))
    c.drawRRect(rrect(-462, -182, 924, 364, 18), paint(0xFFECEFF5))
    c.drawRRect(rrect(-462, -182, 924, 70, 18), paint(0xFF2E5CB8))
    c.drawRect(skia.Rect.MakeXYWH(-462, -140, 924, 28), paint(0xFF2E5CB8))
    label(c, title, -430, -132, 38, WHITE, 'bold')
    c.drawRRect(rrect(380, -168, 62, 46, 8), paint(0xFFE0443A))
    label(c, 'X', 411, -133, 34, WHITE, 'title', 'c')
    c.drawCircle(-360, 10, 62, paint(0xFFFFC21A))
    c.drawCircle(-360, 10, 62, paint(INK, 6))
    label(c, '!', -360, 42, 90, INK, 'title', 'c')
    s1 = calling + '.' * (1 + int(a * 4) % 3) if a < 1.0 else problem
    label(c, s1, -260, -14, min(44, 44 * 690 / text_w(s1, 44, 'bold')), INK, 'bold')
    if a > 1.0: label(c, reason, -260, 46, min(36, 36 * 690 / text_w(reason, 36, 'bold')), 0xFFC0302A, 'bold')
    for j, s_ in enumerate(buttons[:2]):
        x = 120 + j * 200
        c.drawRRect(rrect(x, 100, 170, 60, 10), paint(0xFFD5DAE4 if j == 0 else 0xFFFFD0CC))
        c.drawRRect(rrect(x, 100, 170, 60, 10), paint(INK, 3))
        label(c, s_, x + 85, 142, min(34, 34 * 150 / text_w(s_, 34)), INK, 'title', 'c')
    c.restore()


# ------------------------------------------------------------------ the intro (2D, built from theme.INTRO and monsters.py)
def ik(n, d=None): return K('intro', n, d)
def has(n): return ik(n, -1.) >= 0


INTRO_POS = (('P', 'pup', 270, 430), ('N', 'prowler', 615, 520), ('Q', 'alpha', 960, 620), ('B', 'howler', 1305, 540), ('R', 'brute', 1650, 520))
INTRO_CUTS = []


def setup_intro():
    """sections (each starts with a cut 0.12 s before its marker):
      hook   [0, normal)       the sky, then a closed chess box that rumbles     texts: hook0 (opt.), hook (opt.)
      board  [normal, pawns)   the box opens, 5 normal pieces, eyes (eyes), giant eyes (big, opt.),
                               transform (opt.), they change into the 5 monsters (change)
      pawns knight bishop rook queen   one monster each with its power: lunge / hunt / howl2 (+freeze) / rampage / bite (+turn)
      sf     (optional)        Stockfish sees the queen monster and shows an error box (err)
      so     the big question (beat)          but    the final twist: the weakness (silver)"""
    k = ik
    cine = [n for n in CINE if has(n)]
    if cine:
        names = cine[1:] + ['change', 'pawns', 'knight', 'bishop', 'rook', 'queen'] + (['sf'] if has('sf') else []) + \
                (['file'] if has('file') else []) + ['so', 'but']
        INTRO_CUTS[:] = [(cine[0], 0.)] + [('army' if n == 'change' else n, k(n) - .12) for n in names]
        SFX.extend([(.05, 'alarm', 4), (.05, 'impact')])
        if has('cold2'): SFX.append((k('cold2'), 'roar'))
        if has('earlier'): SFX.extend((k('earlier') + .1 + j * .045, 'tick') for j in range(14))
        if has('gate'): SFX.extend([(k('gate'), 'i_open'), (k('gate') + .3, 'wind')])
        if has('rule'): SFX.append((k('rule'), 'impact'))
        if has('eyes'): SFX.append((k('eyes'), 'ghost'))
        if has('big'): SFX.extend([(k('big') - .2, 'growl')])
        if has('crack'): SFX.extend([(k('crack'), 'crackle'), (k('crack') + .1, 'impact'), (k('crack') + .3, 'alarm', 2)])
    else:
        names = ['normal', 'pawns', 'knight', 'bishop', 'rook', 'queen'] + (['sf'] if has('sf') else []) + \
                (['file'] if has('file') else []) + ['so', 'but']
        INTRO_CUTS[:] = [('hook', 0.)] + [(n, k(n) - .12) for n in names]
    if not cine:
        SFX.extend([(.05, 'powerturn'), (.05, 'wind')])
        if has('hook'): SFX.append((k('hook') - .05, 'impact'))
        SFX.extend((.8 + .7 * j, 'i_rattle') for j in range(int(max(0, k('normal') - 1.3) / .7)))
        SFX.extend([(k('normal'), 'i_open'), (k('normal') + .4, 'appear'), (k('eyes'), 'ghost')])
        if has('big'): SFX.extend([(k('big') - .35, 'roar'), (k('big') + .5, 'growl')])
    if has('transform'): SFX.append((k('transform'), 'whoosh'))
    SFX.extend([(k('change') - .05, 'transform'), (k('change') + .1, 'monsters')])
    SFX.extend((t0, 'cut') for _, t0 in INTRO_CUTS[1:])
    tf, tt = k('freeze', k('howl2') + .7), k('turn', k('bite') + .8)
    SFX.extend([(k('lunge') - .35, 'pounce'), (k('lunge') + .1, 'chomp'),
                (k('hunt') - .2, 'growl'), (k('hunt'), 'chomp'), (k('hunt') + .3, 'chomp'), (k('hunt') + .6, 'chomp'),
                (k('howl2') - .1, 'hiss'), (tf, 'freeze'), (tf + .1, 'freeze'),
                (k('rampage') - .3, 'roar'), (k('rampage'), 'thud'), (k('rampage') + .25, 'thud'), (k('rampage') + .5, 'thud'),
                (k('bite') - .1, 'gulp'), (k('bite') + .05, 'bite'), (tt, 'turn', 3)])
    if has('sf'): SFX.append((k('err', k('sf') + 1.4), 'error'))
    if has('file'):
        SFX.extend((file_row_t(j), 'appear') for j in range(5))
        SFX.extend([(file_row_t(4), 'roar'), (file_row_t(4) + .05, 'impact'), (file_stamp_t(), 'impact')])
    SFX.extend([(k('beat', k('so') + 1.), 'impact'), (k('silver') - .1, 'shine'), (k('silver') + .3, 'burn')])
    return True


def file_row_t(j):
    """when row j (0-4) of the threat file appears: marker f1..f5, else evenly after {k:file}"""
    return ik(f'f{j + 1}', ik('file') + .35 + .5 * j)


def file_stamp_t(): return ik('classified', file_row_t(4) + .9)


THREAT_COLS = (0xFF5FE08A, 0xFFC8E85A, 0xFFFFC83C, 0xFFFF8A3C, 0xFFFF3B4A)


def threat_file(c, t):
    """the advanced hook beat: a classified file that rates every monster from LOW to EXTREME"""
    head, levels, stamp_word = INTRO.get('file', ('THREAT FILE', ('LOW', 'MEDIUM', 'HIGH', 'SEVERE', 'EXTREME'), 'CLASSIFIED'))
    tx = file_row_t(4)
    panel(c, 230, 225, 1460, 790, border=mix(TH.PANEL, WHITE, .25), r=26, fill=0xF00A1118)
    for yy in range(245, 1005, 6): c.drawLine(240, yy, 1680, yy, paint(alpha(WHITE, .025), 1))      # scan lines
    for j in range(5):
        tj = file_row_t(j)
        if t < tj: continue
        f = eout((t - tj) / .3)
        y = 265 + 150 * j
        col = THREAT_COLS[j]
        c.save()
        c.translate(lerp(-120, 0, f), 0)
        c.saveLayerAlpha(None, int(255 * clamp((t - tj) / .15)))
        c.drawRRect(rrect(260, y, 1400, 132, 16), paint(alpha(col, .10 if j < 4 else .16 + .1 * math.sin(t * 9))))
        draw_bug(c, MKIND[j + 1], 365, y + 128, 140, t, j, act=.3 if j < 4 else .6 + .4 * math.sin(t * 6))
        nm = NAMES[j + 1]
        label(c, nm, 480, y + 66, min(54, 54 * 510 / text_w(nm, 54, 'black')), WHITE, 'black')
        label(c, POWER[j + 1], 480, y + 112, 32, mix(ACC[j + 1], WHITE, .3), 'black')
        segs = 2 * (j + 1)
        for q in range(10):
            on = q < segs and t > tj + .08 + .05 * q
            sc = mix(THREAT_COLS[0], THREAT_COLS[4], q / 9.)
            c.drawRRect(rrect(1035 + q * 35, y + 40, 27, 52, 6), paint(sc if on else 0xFF1C2630))
        lv = levels[j]
        label(c, lv, 1645, y + 84, min(46 if j < 4 else 56, (46 if j < 4 else 56) * 250 / text_w(lv, 46 if j < 4 else 56, 'title')), col, 'title', 'r')
        c.restore()
        c.restore()
    if t > tx:                                                       # the last one is off the scale
        g = .5 + .5 * math.sin(t * 9)
        c.drawRRect(rrect(256, 261 + 600, 1408, 140, 18), paint(alpha(THREAT_COLS[4], .5 + .4 * g), 6))
        if t - tx < .25: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(THREAT_COLS[4], .35 * (1 - (t - tx) / .25))))
    stamp(c, stamp_word, 1650, 165, 70, THREAT_COLS[4], t - file_stamp_t(), rot=-9)


# ------------------------------------------------------------------ cinematic hook: 3D plates (art/plates/<name>.jpg + .json) animated in 2D
CINE = ('cold', 'earlier', 'gate', 'hall', 'tube5')
_PLATES = {}


def plate_img(name):
    if name not in _PLATES:
        p = os.path.join(HERE, 'art', 'plates', name + '.jpg')
        im = skia.Image.MakeFromEncoded(skia.Data.MakeWithCopy(open(p, 'rb').read())) if os.path.exists(p) else None
        pts = json.load(open(p[:-4] + '.json')) if os.path.exists(p[:-4] + '.json') else {}
        _PLATES[name] = (im, pts)
    return _PLATES[name]


def plate(c, name, z=1., fx=.5, fy=.5, shake=0., t=0., dark=0.):
    """draw a plate filling the frame, zoomed by z around the plate point (fx, fy) (0..1); returns a mapper plate->screen"""
    im, pts = plate_img(name)
    sc = max(W / im.width(), H / im.height()) * z if im else 1.
    pw, ph = (im.width() * sc, im.height() * sc) if im else (W, H)
    sx = shake * (math.sin(t * 61) + .6 * math.sin(t * 37)) * 9
    sy = shake * (math.cos(t * 53) + .6 * math.sin(t * 29)) * 7
    ox = clamp(W / 2 - fx * pw, W - pw, 0) + sx
    oy = clamp(H / 2 - fy * ph, H - ph, 0) + sy
    if im:
        c.drawImageRect(im, skia.Rect.MakeXYWH(ox, oy, pw, ph), skia.SamplingOptions(skia.FilterMode.kLinear))
    else:
        c.drawRect(skia.Rect.MakeWH(W, H), paint(0xFF050807))
    if dark: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(0xFF000000, dark)))
    return lambda u, v: (ox + u * pw, oy + v * ph), pts


def vignette(c, a=.7):
    g = skia.Paint()
    g.setShader(skia.GradientShader.MakeRadial((W / 2, H / 2), W * .75, [0x00000000, 0x00000000, alpha(0xFF000000, a)], [0, .55, 1]))
    c.drawRect(skia.Rect.MakeWH(W, H), g)


def letterbox(c, a=1.):
    h = 70 * a
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, h), paint(0xFF000000))
    c.drawRect(skia.Rect.MakeXYWH(0, H - h, W, h), paint(0xFF000000))


def cine_hud(c, t, lines, x=90, y=150, col=0xFF9CFF6A):
    """typed security-camera / lab HUD text, top-left"""
    for j, (s_, t0) in enumerate(lines):
        n = int((t - t0) * 30)
        if n <= 0: continue
        s2 = s_[:n] + ('_' if n < len(s_) and int(t * 6) % 2 else '')
        label(c, s2, x, y + j * 52, 40, col, 'mono')


def rec_dot(c, t, label_='REC  CAM 07'):
    if int(t * 2) % 2: c.drawCircle(W - 330, 112, 14, paint(0xFFFF3030))
    label(c, label_, W - 300, 126, 36, WHITE, 'mono')


def alarm_wash(c, t, a=1., col=0xFFFF2A1A, speed=3.):
    k = (.5 + .5 * math.sin(t * speed * math.tau)) ** 2
    c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(col, .28 * a * k)))


def eye_glow(c, x, y, s, a, col=0xFF9CFF6A):
    if a <= 0: return
    for sx in (-1, 1):
        glow_circle(c, x + sx * s * .55, y, s * 1.6, col, .55 * a)
        c.drawCircle(x + sx * s * .55, y, s * .32 * a, paint(mix(col, WHITE, .6)))


def cracks2(c, x, y, r, a, seed=5):
    """glass cracks growing from (x, y)"""
    if a <= 0: return
    rr = random.Random(seed)
    for k in range(11):
        ang = rr.uniform(0, math.tau)
        ln = r * rr.uniform(.5, 1.) * clamp(a * 1.4 - k * .05)
        if ln <= 0: continue
        pts = [(x, y)]
        px, py = x, y
        for q in range(4):
            ang += rr.uniform(-.5, .5)
            px += math.cos(ang) * ln / 4
            py += math.sin(ang) * ln / 4
            pts.append((px, py))
        pa = skia.Path()
        pa.moveTo(*pts[0])
        for p_ in pts[1:]: pa.lineTo(*p_)
        c.drawPath(pa, paint(alpha(0xFF000000, .5), 7))
        c.drawPath(pa, paint(0xEEFFFFFF, 3))
    c.drawCircle(x, y, 10 * min(1, a * 3), paint(WHITE))


def big_title(c, s_, y, size, col, age, left, **kw):
    pop_text(c, s_, 960, y, min(size, size * 1700 / text_w(s_, size)), col, age, left, **kw)


def cine_section(c, t, name, a, d):
    """the cinematic sections of the hook; returns True when drawn"""
    k = ik
    TXT = INTRO.get('cine', {})
    if name == 'cold':                                              # flash-forward: the breach
        u = clamp(t / max(1., d))
        tp, pts = plate(c, 'breach', lerp(1.0, 1.18, eio(u)), .42, .45, shake=.6 + .6 * (t > k('cold2', 99)), t=t)
        alarm_wash(c, t, 1., speed=1.6)
        if 'tube4' in pts:
            ex, ey = tp(*pts['tube4'][:2])
            eye_glow(c, ex, ey, 34, clamp(t / .4), 0xFFFF3B2A)
        vignette(c, .85)
        letterbox(c)
        rec_dot(c, t)
        cine_hud(c, t, [(TXT.get('hud1', 'SECTOR 7 // DAY 3'), .1), (TXT.get('hud2', 'STATUS: BREACH'), .6)], col=0xFFFF6A5A)
        if t > k('cold2', 99): big_title(c, TXT.get('breach', 'CONTAINMENT BREACH'), 900, 140, RED, t - k('cold2'), d - a, rot=-2, drips=8)
        if a < .25: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(0xFFFFFFFF, .7 * (1 - a / .25))))
        return True
    if name == 'earlier':                                           # "3 DAYS EARLIER"
        c.drawRect(skia.Rect.MakeWH(W, H), paint(0xFF020403))
        s_ = TXT.get('earlier', '3 DAYS EARLIER')
        n = int(a * 22)
        label(c, s_[:n], 960, 580, 110, WHITE, 'title', 'c')
        if n < len(s_) and int(t * 8) % 2: c.drawRect(skia.Rect.MakeXYWH(960 + text_w(s_[:n], 110) / 2 + 10, 490, 16, 100), paint(WHITE))
        glitch(c, t, a, .3)
        return True
    if name == 'gate':                                              # the lab gate + Dr. Pawn walks in
        u = clamp(a / max(1., d))
        tp, pts = plate(c, 'gate', lerp(1.04, 1.16, u), .5, .55, t=t)
        alarm_wash(c, t, .35, speed=.8)
        vignette(c, .7)
        im = art(TH.HOST.get('image', 'host'))
        f = eout(clamp(a / 1.4))
        x, y = lerp(-200, 520, f), 1000 - abs(math.sin(a * 7)) * 18 * (1 - f)
        if im:
            h = 520
            w = h * im.width() / im.height()
            c.drawOval(skia.Rect.MakeXYWH(x - w * .45, y - 20, w * .9, 40), paint(0x90000000, 0, 10))
            c.drawImageRect(im, skia.Rect.MakeXYWH(x - w / 2, y - h, w, h), skia.SamplingOptions(skia.FilterMode.kLinear))
        letterbox(c)
        cine_hud(c, t, [(TXT.get('hud3', 'NEW EMPLOYEE: DR. PAWN'), k('gate') + .3), (TXT.get('hud4', 'ACCESS: LEVEL 1'), k('gate') + 1.)])
        if t > k('rule', 99): big_title(c, TXT.get('rule', 'RULE #1: NEVER OPEN TUBE 5'), 900, 112, RED, t - k('rule'), d - a, rot=-2, drips=6)
        return True
    if name == 'hall':                                              # the corridor of tubes, eyes open
        u = clamp(a / max(1., d))
        te = k('eyes', 99)
        tp, pts = plate(c, 'hall_dark' if t < te else 'hall', lerp(1.0, 1.32, eio(u)), .5, .5, t=t)
        for j in range(5):
            if f'tube{j}' in pts:
                ex, ey = tp(*pts[f'tube{j}'][:2])
                sz = 40 * (pts[f'tube{j}'][2] and 6 / max(2., pts[f'tube{j}'][2])) * lerp(1., 1.32, eio(u))
                eye_glow(c, ex, ey, sz, clamp((t - te - .12 * j) / .3), 0xFFFF3B2A if j == 4 else 0xFF9CFF6A)
        vignette(c, .6)
        letterbox(c)
        if k('normal', 99) < t < te: big_title(c, INTRO['normal'], 160, 104, WHITE, t - k('normal'), te - t, glow=False, rot=-2)
        if t > te: big_title(c, INTRO['eyes'], 160, 104, mix(GLOW, WHITE, .3), t - te, d - a, glow=False, rot=-2)
        return True
    if name == 'tube5':                                             # tube five cracks
        u = clamp(a / max(1., d))
        tc = k('crack', 99)
        tp, pts = plate(c, 'tube5', lerp(1.0, 1.25, eio(u)), .5, .45, shake=.8 * clamp((t - tc) / .3), t=t)
        alarm_wash(c, t, clamp((t - tc + .3) / .4), speed=2.)
        if 'eyes' in pts:
            ex, ey = tp(*pts['eyes'][:2])
            eye_glow(c, ex, ey, 50, .6 + .4 * math.sin(t * 5) ** 2, 0xFFFF3B2A)
        if 'glass_c' in pts:
            gx, gy = tp(*pts['glass_c'][:2])
            cracks2(c, gx + 60, gy - 40, 520, clamp((t - tc) / .6), 9)
        vignette(c, .7)
        letterbox(c)
        if t < tc: big_title(c, INTRO['big'], 160, 140, RED, t - k('big'), tc - t, rot=-2, drips=8)
        else: big_title(c, TXT.get('crack', 'CRACK!'), 160, 170, WHITE, t - tc, d - a, rot=3)
        if 0 <= t - tc < .2: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(0xFFFFFFFF, .8 * (1 - (t - tc) / .2))))
        return True
    if name == 'army':                                              # the glass explodes: the 5 mutants
        tp, pts = plate(c, 'hall', 1.3, .5, .5, t=t, dark=.55)
        alarm_wash(c, t, .5, speed=1.)
        tc = k('change')
        for j, (sym, kind, x, h) in enumerate(INTRO_POS):
            a2 = t - tc - .07 * j
            if a2 < 0: continue
            shade_at(c, x, 1010, h * .8)
            draw_bug(c, kind, x, 1010, h * back(a2 / .35, 2.4), t, j, act=clamp(1 - a2))
            transform_flash(c, x, 1010 - h * .45, h * .6, a2)
        vignette(c, .5)
        if 0 <= t - tc < .2: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(GLOW_L, .8 * (1 - (t - tc) / .2))))
        if t > tc: big_title(c, INTRO['army'], 170, 180, GLOW, t - tc, 9, rot=-2, drips=10)
        return True
    if name == 'sf' and plate_img('monitor')[0] is not None:       # Stockfish on the lab computer
        tp, pts = plate(c, 'monitor', lerp(1.0, 1.12, clamp(a / max(1., d))), .5, .45, t=t)
        alarm_wash(c, t, .3, speed=.8)
        vignette(c, .6)
        te = k('err', k('sf') + 1.4)
        if all(('scr_' + q) in pts for q in ('tl', 'br')):
            xa, ya = tp(*pts['scr_tl'][:2]); xb, yb = tp(*pts['scr_br'][:2])
            x0, x1, y0, y1 = min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb)
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
            c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), paint(0xFF06121E))
            sc_ = (x1 - x0) / 1000
            c.translate(x0, y0); c.scale(sc_, sc_)
            avatar_fish(c, 110, 250, 240, t, mood='bad' if t > te - .3 else 'ok')
            label(c, TH.SF_NAME, 480, 230, 64, 0xFF8FE3D0, 'title')
            prog = clamp((t - k('sf')) / max(.5, te - k('sf')))
            c.drawRRect(rrect(480, 290, 440, 40, 10), paint(0xFF1C2E3E))
            c.drawRRect(rrect(480, 290, 440 * prog, 40, 10), paint(0xFF4ADE80 if t < te else 0xFFFF4A3A))
            label(c, INTRO['err'][1] + '...' if t < te else INTRO['err'][2], 480, 400, 40, WHITE, 'bold')
            if t > te: label(c, INTRO['err'][3], 480, 455, 29, 0xFFFF6A5A, 'bold')
            c.restore()
        glitch(c, t, t - te)
        letterbox(c)
        return True
    if name == 'so' and plate_img('board')[0] is not None:         # can they beat Stockfish?
        tp, pts = plate(c, 'board', lerp(1.0, 1.15, clamp(a / max(1., d))), .5, .55, t=t)
        alarm_wash(c, t, .25, speed=.6)
        vignette(c, .7)
        letterbox(c)
        return True
    if name == 'file' and plate_img('hall')[0] is not None:
        plate(c, 'hall', 1.15, .5, .5, t=t, dark=.7)
        threat_file(c, t)
        return True
    return False


def intro_overlays(c, t, name):
    k = ik
    if name == 'file':
        hd = INTRO.get('file', ('THREAT FILE',))[0]
        pop_text(c, hd, 960, 165, min(100, 100 * 1500 / text_w(hd, 100)), WHITE, t - k('file'), 9, glow=False, rot=-1.5)
    if name == 'so':
        q1, q2 = INTRO['question']
        pop_text(c, q1, 960, 200, min(104, 104 * 1780 / text_w(q1, 104)), GLOW, t - k('so'), 9, drips=11, rot=-1.5)
        pop_text(c, q2, 960, 900, min(124, 124 * 1780 / text_w(q2, 124)), WHITE, t - k('beat', k('so') + 1.), 9, glow=False, rot=-1.5)


def scene_intro(c, t):
    k = ik
    i = max(j for j, (_, x) in enumerate(INTRO_CUTS) if t >= x or j == 0)
    name, c0 = INTRO_CUTS[i]
    c1 = INTRO_CUTS[i + 1][1] if i + 1 < len(INTRO_CUTS) else scene_range('intro')[1]
    a, d = t - c0, max(.1, c1 - c0)
    pw = INTRO['powers']
    if cine_section(c, t, name, a, d):
        if name in ('sf', 'so', 'file'): intro_overlays(c, t, name)
        return
    if name == 'hook':                                              # the sky, then the rumbling chess box
        tn = k('normal')
        u = eio(clamp((t - .4) / max(1., tn - 1.4)))               # from the sky down to the box
        zz = lerp(1.75, 1., u)
        cx, cy = clamp(lerp(1430, 960, u), 960 / zz, W - 960 / zz), clamp(lerp(330, 540, u), 540 / zz, H - 540 / zz)
        c.save()
        c.translate(960, 540)
        c.scale(zz, zz)
        c.translate(-cx, -cy)
        dark_floor(c, t, GLOW, warm=.5)
        night_sky(c, t, (1480, 260, 150), 1.)
        draw_box(c, 960, 1000, 0, t, .3 + .7 * max(0, math.sin(t * 2.6)) ** 6)
        c.restore()
        if has('hook0'): pop_text(c, INTRO['hook0'], 960, 895, min(92, 92 * 1700 / text_w(INTRO['hook0'], 92)), WHITE, t - k('hook0'),
                                  (k('hook') if has('hook') else c1) - t, glow=False, rot=-1.5)
        if has('hook'): pop_text(c, INTRO['hook'], 960, 200, min(170, 170 * 1750 / text_w(INTRO['hook'], 170)), GLOW, t - k('hook'), c1 - t, rot=-2, drips=10)
        return
    if name == 'normal':                                            # the box opens: normal pieces... with eyes... monsters
        tn, te, tc = k('normal'), k('eyes'), k('change')
        tb, tt = k('big', -1.), k('transform', -1.)
        zin = 1 + .12 * eio(clamp((t - te) / max(.5, tc - te))) if t < tc else lerp(1.12, 1., eout((t - tc) / .5))
        c.save()
        c.translate(960, 760)
        c.scale(zin, zin)
        c.translate(-960, -760)
        dark_floor(c, t, GLOW, warm=.6)
        night_sky(c, t, (1560, 190, 110), 1., dark=.7 * clamp((t - tb) / .5) * (1 - clamp((t - tc) / .4)) if tb >= 0 else 0.)
        if tb >= 0 and t > tb - .05:                                # something big watches from the dark
            ga = back((t - tb) / .35, 1.6) * (1 - clamp((t - tc) / .35))
            if ga > 0:
                glow_circle(c, 960, 330, 520, GLOW, .25 * ga)
                for sx in (-1, 1): artkit.eye(c, 960 + sx * 165, 330, 80 * ga, (0., .3), .75, -sx, 1.)
        op = clamp((t - tn + .05) / .45)
        c.save()
        c.translate(960, 800)
        c.scale(.62, .62)
        c.translate(-960, -800)
        draw_box(c, 960, 800, op, t, 0.)
        c.restore()
        for j, (sym, kind, x, h) in enumerate(INTRO_POS):
            a1 = t - tn - .12 - .09 * j                             # jumps out of the box to its place
            if a1 <= 0: continue
            f = clamp(a1 / .45)
            px, py = lerp(960, x, eout(f)), lerp(720, 1010, f) - math.sin(f * math.pi) * 260
            a2 = t - tc - .07 * j
            shade_at(c, x, 1010, h * .8 * f)
            if a2 < 0:
                draw_std(c, sym, px, py, h * .62 * lerp(.4, 1., eout(f)))
                if f >= 1: tell_eyes(c, sym, px, py, h * .62, t, clamp((t - te) * 2), j)
            else: draw_bug(c, kind, x, 1010, h * back(a2 / .35, 2.4), t, j, act=clamp(1 - a2))
            transform_flash(c, x, 1010 - h * .45, h * .6, a2)
        c.restore()
        if 0 <= t - tc < .2: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(GLOW_L, .8 * (1 - (t - tc) / .2))))
        if a < .13: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(GLOW_L, .5 * (1 - a / .13))))
        nb = tb if tb >= 0 else (tt if tt >= 0 else tc)
        big_txt = lambda s_, sz: min(sz, sz * 1750 / text_w(s_, sz))
        pop_text(c, INTRO['normal'], 960, 150, big_txt(INTRO['normal'], 104), WHITE, t - tn - .2, te - t, glow=False, rot=-2)
        if t > te: pop_text(c, INTRO['eyes'], 960, 150, big_txt(INTRO['eyes'], 104), mix(EYE_GLOW_COL, WHITE, .3), t - te, nb - t, glow=False, rot=-2)
        if tb >= 0 and t > tb: pop_text(c, INTRO['big'], 960, 130, big_txt(INTRO['big'], 130), RED, t - tb, tc - t, rot=-2, drips=8)
        if tt >= 0 and t > tt: pop_text(c, INTRO['transform'], 960, 130, big_txt(INTRO['transform'], 110), WHITE, t - tt, tc - t + .05, glow=False, rot=-2)
        if t > tc: pop_text(c, INTRO['army'], 960, 170, big_txt(INTRO['army'], 180), GLOW, t - tc, 9, rot=-2, drips=10)
        return
    z = 1 + .07 * a / d
    c.save()
    c.translate(960, 640)
    c.scale(z, z)
    c.translate(-960, -640)
    if name == 'pawns':                                             # pawn monster: lunge onto a knight
        dark_floor(c, t, ACC[1])
        night_sky(c, t, (1790, 120, 60), 1., land=False)
        tl = k('lunge')
        f = clamp((t - tl + .45) / .45)
        if t < tl + .05: scared_prey(c, 'n', 1400, 1000, 400, t)
        big_crumbs(c, 1400, 820, t - tl - .05, 9, 3)
        scared_prey(c, 'p', 900, 1000, 300, t + 2)
        x = lerp(380, 1400, f)
        shade_at(c, x, 1030, 360)
        draw_bug(c, 'pup', x, 1030 - math.sin(f * math.pi) * 520, 560, t, 0, act=1 if tl - .6 < t < tl + .6 else .2)
        if t > tl: pop_text(c, pw[1][0], 960, 330, min(170, 170 * 1700 / text_w(pw[1][0], 170)), ACC[1], t - tl, 9, rot=-4)
        if 0 <= t - tl < .7: claw_marks(c, 1400, 700, 420, clamp((t - tl) / .08) * clamp((tl + .7 - t) / .3))
    elif name == 'knight':                                          # knight monster: 3 bites in one turn
        dark_floor(c, t, ACC[2])
        night_sky(c, t, (1790, 120, 60), 1., land=False)
        th = k('hunt')
        spots = [(700, 'p', 240), (1100, 'b', 300), (1520, 'r', 300)]
        x, y = 260, 1030
        for j, (px, sym, w) in enumerate(spots):
            tt = th + .3 * j
            if t < tt: scared_prey(c, sym, px, 1000, w, t + j)
            big_crumbs(c, px, 830, t - tt, 7 + j, 2)
            if t >= tt - .3:
                f = clamp((t - tt + .3) / .3)
                x0 = 260 if j == 0 else spots[j - 1][0]
                x = lerp(x0, px, f)
                y = 1030 - math.sin(f * math.pi) * 300
            if 0 <= t - tt < .5: pop_text(c, POP['hunt'].format(n=j + 1), px, 520, 90, WHITE, t - tt, .5 - (t - tt), rot=-6 + 6 * j, glow=False)
        for j, (px, _, _) in enumerate(spots):                      # where it lands
            if t > th + .3 * j - .3: c.drawOval(skia.Rect.MakeXYWH(px - 110, 1010, 220, 40), paint(0xFF07050A))
        shade_at(c, x, 1030, 380)
        draw_bug(c, 'prowler', x, y, 480, t, 0, flip=True, act=1 if th - .4 < t < th + 1.2 else .2)
        if t > th + .8: pop_text(c, pw[2][0], 960, 320, min(120, 120 * 1700 / text_w(pw[2][0], 120)), ACC[2], t - th - .8, 9, rot=-3)
    elif name == 'bishop':                                          # bishop monster: power waves freeze the enemies
        dark_floor(c, t, ACC[3])
        night_sky(c, t, (1790, 120, 60), 1., land=False)
        th = k('howl2')
        tf = k('freeze', th + .7)
        tc = max(tf, th + 1.5)
        fr = clamp((t - tf) / .3)
        for j, (px, sym, w) in enumerate(((1250, 'q', 320), (1630, 'n', 280))):
            for q in range(3): sound_rings(c, 700, 680, px - 40, 1000 - w * .55, t - th - .1 * j - .35 * q, ACC[3])
            scared_prey(c, sym, px, 1000, w, t + j, fr)
        u = t - th                                                  # a ring on the ground at its feet
        if 0 <= u < 1.4:
            c.drawOval(skia.Rect.MakeXYWH(480 - 600 * eout(u / 1.4), 1030 - 90 * eout(u / 1.4), 1200 * eout(u / 1.4), 180 * eout(u / 1.4)),
                       paint(alpha(ACC[3], .8 * (1 - u / 1.4)), 10))
        shade_at(c, 480, 1030, 420)
        draw_bug(c, 'howler', 480, 1030, 640, t, 0, act=clamp((t - th + .2) / .3) * clamp((th + 2. - t) / .4))
        w1, w2 = (tuple(pw[3]) + ('',))[:2]
        if th < t < tc or not w2: pop_text(c, w1, 1250, 330, min(130, 130 * 1250 / text_w(w1, 130)), ACC[3], t - th, (tc - t) if w2 else 9, rot=-3)
        if w2 and t >= tc: pop_text(c, w2, 1300, 340, min(120, 120 * 1200 / text_w(w2, 120)), ICE_L, t - tc, 9, rot=3)
    elif name == 'rook':                                            # rook monster: rampage down a line
        dark_floor(c, t, ACC[4])
        tr = k('rampage')
        spots = [(720, 'p', 230), (1050, 'n', 280), (1380, 'b', 300)]
        x = lerp(260, 1480, clamp((t - tr + .15) / .9) ** .8)
        for j, (px, sym, w) in enumerate(spots):
            tt = tr + .25 * j
            if t < tt: scared_prey(c, sym, px, 1000, w, t + j)
            big_crumbs(c, px, 830, t - tt, 3 + j, 2)
        streak(c, 260, 720, 1480, 720, (t - tr + .15) * .6, .8, ACC[4])
        shade_at(c, x, 1030, 460)
        draw_bug(c, 'brute', x, 1030, 560, t, 0, act=1 if tr - .5 < t < tr + 1.2 else .3)
        if t > tr + .6: pop_text(c, pw[4][0], 960, 330, min(190, 190 * 1700 / text_w(pw[4][0], 190)), ACC[4], t - tr - .6, 9, rot=-3)
    elif name == 'queen':                                           # queen monster: bites a rook, it joins my side
        dark_floor(c, t, ACC[5])
        night_sky(c, t, (1790, 120, 60), 1., dark=.5, land=False)
        tb, tt_ = k('bite'), k('turn', k('bite') + .8)
        shade_at(c, 640, 1030, 560)
        draw_bug(c, 'alpha', 640, 1030, 700, t, 0, act=clamp((t - tb + .5) / .3) * clamp((tb + 1. - t) / .4))
        if t < tb + .05: scared_prey(c, 'r', 1360, 1000, 360, t)
        elif t >= tt_ + .05:
            g = back((t - tt_) / .35, 2.4)
            shade_at(c, 1360, 1030, 380)
            draw_bug(c, 'brute', 1360, 1030, 500 * g, t, 3, flip=True, act=clamp(1 - (t - tt_)))
        transform_flash(c, 1360, 800, 360, t - tt_)
        bite_marks(c, 1360, 760, 260, t - tb)
        w1, w2 = (tuple(pw[5]) + ('',))[:2]
        if w2 and t > tt_ + .1: pop_text(c, w2, 960, 320, min(110, 110 * 1700 / text_w(w2, 110)), ACC[5], t - tt_ - .1, 9, rot=-3)
        elif t > tb: pop_text(c, w1, 960, 320, min(160, 160 * 1700 / text_w(w1, 160)), ACC[5], t - tb, 9, rot=-3)
    elif name == 'sf':                                              # gag: Stockfish's error box
        dark_floor(c, t, ACC[5], warm=.8)
        night_sky(c, t, (1700, 150, 70), 1., land=False)
        glow_circle(c, 1480, 640, 620, ACC[5], .3)
        rim_art(c, 'alpha', 1500, 1060, 760, 1., .35, ACC[5], 16, 1)
        te = k('err', k('sf') + 1.4)
        avatar_fish(c, 170, 300, 520, t, mood='bad' if t > te - .3 else 'ok')
        error_box(c, t, te)
    elif name == 'so':                                              # can they beat Stockfish?
        dark_floor(c, t, GLOW, warm=1)
        night_sky(c, t, (1720, 520, 80), 1.)
        for j, x, h in ((1, 270, 330), (2, 1650, 400), (3, 570, 480), (4, 1350, 480), (5, 960, 660)):
            shade_at(c, x, 1040, h * .8)
            draw_bug(c, MKIND[j], x, 1040, h, t, j, flip=x > 960, act=.4)
        g = skia.Paint()
        g.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, 520)], [0xCC090504, 0x00090504]))
        c.drawRect(skia.Rect.MakeXYWH(-80, -80, W + 160, 600), g)
    elif name == 'file':                                            # the threat file (LOW ... EXTREME)
        dark_floor(c, t, GLOW, warm=.4)
        night_sky(c, t, (1790, 120, 60), 1., dark=.6, land=False)
        threat_file(c, t)
    else:                                                           # but... the weakness
        dark_floor(c, t, WCOL, warm=1)
        tsv = k('silver')
        if t > tsv - .2: glow_circle(c, 1350, 600, 1100, WCOL, .45 * clamp((t - tsv + .2) / .4))
        avatar_fish(c, 300, 300, 560, t, mood='ok')
        for j, (x, h) in enumerate(((1100, 360), (1640, 380), (1370, 520))):
            q = back((t - tsv + .3 - .12 * j) / .3, 1.6)
            if t > tsv - .3 + .12 * j:
                shade_at(c, x, 1030, h * .7)
                draw_bug(c, 'silver', x, 1030, h * q, t, j)
        if 0 <= t - tsv < .25: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(mix(WCOL, WHITE, .7), .8 * (1 - (t - tsv) / .25))))
    c.restore()
    if a < .13: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(GLOW_L, .5 * (1 - a / .13))))
    nxt = ['pawns', 'knight', 'bishop', 'rook', 'queen', 'sf' if has('sf') else 'so']
    for j in range(5):                                              # name banners
        t0, t1 = k(nxt[j]), k(nxt[j + 1]) - .2
        nm = SINGLE[j + 1]
        if t0 <= t < t1: pop_text(c, nm, 80, 120, min(112, 112 * 1100 / text_w(nm, 112)), mix(ACC[j + 1], WHITE, .25), t - t0, t1 - t, align='l', drips=6, rot=-2.5)
    if name == 'sf':
        te = k('err', k('sf') + 1.4)
        if t < te: pop_text(c, INTRO['sf'], 450, 900, 90, 0xFF8FE3D0, t - k('sf'), te - t, glow=False, rot=-2)
        glitch(c, t, t - te)
    if name == 'file':
        hd = INTRO.get('file', ('THREAT FILE',))[0]
        pop_text(c, hd, 960, 165, min(100, 100 * 1500 / text_w(hd, 100)), WHITE, t - k('file'), 9, glow=False, rot=-1.5)
    if name == 'so':
        q1, q2 = INTRO['question']
        pop_text(c, q1, 960, 180, min(104, 104 * 1780 / text_w(q1, 104)), GLOW, t - k('so'), 9, drips=11, rot=-1.5)
        pop_text(c, q2, 960, 335, min(124, 124 * 1780 / text_w(q2, 124)), WHITE, t - k('beat', k('so') + 1.), 9, glow=False, rot=-1.5)
    if name == 'but':
        q1, q2 = INTRO['twist']
        pop_text(c, q1, 960, 130, min(104, 104 * 1780 / text_w(q1, 104)), WHITE, t - k('but'), 9, glow=False, rot=-1.5)
        pop_text(c, q2, 960, 985, min(104, 104 * 1780 / text_w(q2, 104)), WCOL, t - k('silver'), 9, rot=-1.5)





def scene_rules(c, t):
    k = lambda n: K('rules', n)
    backdrop(c, t)
    tst = k('meter') - .25
    if t < tst:                                                     # we see monsters, Stockfish sees pawns
        sq = 190
        rev = t - k('monster')
        for side in (0, 1):
            c.save()
            c.clipRect(skia.Rect.MakeXYWH(side * 960, 0, 960, H))
            x0 = side * 960 + 100 + (12 if side else -12)
            board_squares(c, x0, 260, sq, 4, 4, False, side)
            if side == 0 and rev > 0: c.drawRect(skia.Rect.MakeXYWH(x0, 260, sq * 4, sq * 4), paint(alpha(0xFF0A1440, .4 * clamp(rev / .3))))
            for i in range(4):
                x, yb = x0 + (i + .5) * sq, 260 + 2.43 * sq
                c.drawOval(skia.Rect.MakeXYWH(x - 62, yb - 14, 124, 24), paint(0x50000000, 0, 5))
                if side == 0 and rev > i * .09:
                    draw_bug(c, 'pup', x, yb, 220 * back((rev - i * .09) / .28), t, i * .7, act=max(0, 1 - rev))
                    transform_flash(c, x, yb - 90, 120, rev - i * .09)
                else: draw_std(c, 'P', x, yb + math.sin(t * 2 + i) * 2, 190)
            c.restore()
        x0 = 960 + 112
        sy = 260 + ((t * 420) % 760)
        g = skia.Paint()
        g.setShader(skia.GradientShader.MakeLinear([(0, sy - 60), (0, sy)], [alpha(GRN, 0), alpha(GRN, .25)]))
        c.drawRect(skia.Rect.MakeXYWH(x0, sy - 60, 760, 60), g)
        c.drawRect(skia.Rect.MakeXYWH(x0, sy, 760, 4), paint(0xCC62F0A0))
        zig = skia.Path()
        zig.moveTo(960, -20)
        for q in range(24): zig.lineTo(960 + (16 if q % 2 else -16), q * 50)
        c.drawPath(zig, paint(INK, 26))
        c.drawPath(zig, paint(GLOW, 11))
        a = t - k('sf')
        if a > 0:
            avatar_fish(c, 1075, 62, 120, t, blind=t < k('normal'))
            pop_text(c, TX['sf_sees'], 1540, 120, min(72, 72 * 760 / text_w(TX['sf_sees'], 72)), 0xFF8FE3D0, a, 9, rot=0, glow=False)
            lab = TX['scan'] if t < k('normal') + .3 else TX['scan2']
            n = int((t - (k('sf') + .25 if t < k('normal') + .3 else k('normal') + .3)) * 34)
            label(c, '> ' + lab[:max(0, n)], 1084, 236, 40, 0xFF62F0A0, 'mono')
        if rev > -.2: pop_text(c, TX['we_see'], 480, 130, min(96, 96 * 820 / text_w(TX['we_see'], 96)), GLOW, rev + .2, 9, rot=-2, drips=5)
        if 0 < rev < .25: c.drawRect(skia.Rect.MakeXYWH(0, 0, 960, H), paint(alpha(GLOW_L, .7 * (1 - rev / .25))))
        if rev > .1: pop_text(c, TX['we_see_big'], 480, 930, min(92, 92 * 860 / text_w(TX['we_see_big'], 92)), RED, rev - .1, 9, rot=2)
        if t > k('normal') + .3: pop_text(c, TX['just'], 1452, 930, min(84, 84 * 840 / text_w(TX['just'], 84)), GRN, t - k('normal') - .3, 9, rot=-2)
        return
    if t < k('five') - .25:                                         # the power-turn countdown
        a = t - tst
        night_sky(c, t, (1700, 150, 70), 1., land=False)
        pop_text(c, PT['rule_top'], 960, 170, min(96, 96 * 1750 / text_w(PT['rule_top'], 96)), WHITE, a, 9, glow=False, rot=-1.5)
        pop_text(c, PT['rule_big'], 960, 300, min(140, 140 * 1750 / text_w(PT['rule_big'], 140)), GLOW, t - k('third'), 9, rot=-1.5, drips=8)
        for j in range(3):
            b = t - tst - .2 - .25 * j
            if b <= 0: continue
            x = 560 + j * 400
            full = j == 2
            q = back(b / .3, 2)
            c.save()
            c.translate(x, 640)
            c.scale(q, q)
            turn_icon(c, 0, 0, 120, 1. if full and t > k('third') else (.35 if j == 0 else .6 if j == 1 else .85), t,
                      (.5 + .2 * math.sin(t * 6)) if full and t > k('third') else 0)
            label(c, f'MOVE {j + 1}', 0, 200, 54, GLOW if full else 0xFFD9BBA0, 'title', 'c')
            label(c, PT['rule_on'] if full else PT['rule_off'], 0, 256, min(40, 40 * 380 / text_w(PT['rule_on'] if full else PT['rule_off'], 40, 'black')), GLOW if full else 0xFF9A8AA8, 'black', 'c')
            c.restore()
        if t > k('wait'): pop_text(c, PT['rule_rest'], 960, 985, min(84, 84 * 1750 / text_w(PT['rule_rest'], 84)), 0xFFD9BBA0, t - k('wait'), 9, glow=False, rot=-1.5)
        return
    top_slime(c, t)
    army = t > k('final') - .1
    team = k('each') - .15 < t <= k('final') - .1
    if not team: pop_text(c, TX['final'] if army else TX['stages'], 960, 160, 112, GOLD if army else GLOW, t - (k('final') if army else k('five')), 9, drips=7)
    hs = (300, 360, 380, 360, 430)
    tv = k('five') - .25
    fill = clamp((t - tv) / 1.3)
    c.drawRRect(rrect(170, 862, 1580, 34, 17), paint(0xFF160C08))
    if t < k('first'): c.drawRRect(rrect(176, 868, 1568 * fill, 22, 11), paint(alpha(GLOW, .5)))
    else: c.drawRRect(rrect(176, 868, 12 + (1556 if army else 265) * (eout((t - k('final')) / .5) if army else 1), 22, 11), paint(GOLD if army else GLOW))
    for i in range(5):
        kind, h = MKIND[i + 1], hs[i]
        x = 280 + i * 340
        a = t - tv - i * .13
        if a < 0: continue
        on = army or (i == 0 and t > k('first')) or (i == 4 and t > k('last'))
        acc = ACC[i + 1] if army else GLOW
        sp = skia.Path()
        for q, (xx, yy) in enumerate(((x - 30, -20), (x + 30, -20), (x + 165, 850), (x - 165, 850))): (sp.lineTo if q else sp.moveTo)(xx, yy)
        sp.close()
        g = skia.Paint(AntiAlias=True)
        g.setShader(skia.GradientShader.MakeLinear([(x, 120), (x, 850)], [0, alpha(acc if on else 0xFF8C7AA5, .36 if on else .12)]))
        c.drawPath(sp, g)
        y = 850 - 60 * (1 - back(a / .3, 1.5))
        if army:
            j = back((t - k('final') - i * .07) / .25, 2.2)
            draw_bug(c, kind, x, y, h * (.85 + .15 * j), t, i)
        elif on and i == 0: draw_bug(c, kind, x, y, h * (.85 + .25 * back((t - k('first')) / .25, 2.4)), t, 0, act=max(0, 1 - (t - k('first')) * 2))
        else:
            rim_art(c, kind, x, y, h, 1 if on else .55, 0, GLOW, 13 if on else 7, clamp((t - k('last')) / .3) if on else 0)
        c.drawCircle(x, 879, 37, paint(INK))
        c.drawCircle(x, 879, 31, paint(acc if on else 0xFF3A2E4C))
        label(c, str(i + 1), x, 893, 40, WHITE, 'title', 'c')
        if on and not army: pop_text(c, TX['first'] if i == 0 else TX['last'], x, 985, 72, GRN if i == 0 else RED, t - (k('first') if i == 0 else k('last')) - .2, 9, rot=-3)
    if army: pop_text(c, TX['all'], 960, 985, min(84, 84 * 1750 / text_w(TX['all'], 84)), RED, t - k('all'), 9, rot=-2)
    if team:
        f = clamp((t - k('each') + .15) / .2)
        c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(0xFF0B0612, .86 * f)))
        top_slime(c, t)
        pop_text(c, TX['each'], 960, 170, min(100, 100 * 1750 / text_w(TX['each'], 100)), WHITE, t - k('each'), 9, rot=-1.5, glow=False)
        for j, (cue, cap, acc) in enumerate((('king', TX['king'], GOLD), ('pawns', TX['pawns'], GRN), ('newest', TX['newest'], GLOW))):
            a = t - k(cue) + .05
            if a <= 0: continue
            x = 390 + j * 570
            c.save()
            c.translate(x, 590 + 6 * math.sin(t * 2.2 + j))
            z_ = back(a / .28, 2)
            c.scale(z_, z_)
            c.drawRRect(rrect(-250, -300, 500, 640, 34), paint(INK))
            c.drawRRect(rrect(-240, -290, 480, 620, 30), paint(0xFF1E1830))
            c.drawRRect(rrect(-240, -290, 480, 620, 30), paint(acc, 7))
            glow_circle(c, 0, -30, 230, acc, .35)
            if j == 0: draw_std(c, 'K', 0, 200, 340)
            elif j == 1:
                for q in range(8): draw_std(c, 'P', -165 + (q % 4) * 110, (30, 205)[q // 4] + 4 * math.sin(t * 3 + q), 128)
            else:
                m = 1 + int(a / .42) % 5
                draw_bug(c, MKIND[m], 0, 200, {1: 340, 2: 400, 3: 420, 4: 380, 5: 430}[m], t, m)
            label(c, cap, 0, 296, min(56, 56 * 430 / text_w(cap, 56)), WHITE, 'title', 'c')
            c.restore()
        for j, x in enumerate((675, 1245)):
            if t > k(('pawns', 'newest')[j]): pop_text(c, '+', x, 590, 120, WHITE, t - k(('pawns', 'newest')[j]), 9, rot=0, glow=False)


def fact_box(c, t, stage, t0):
    """the real fact behind the monster"""
    if t < t0: return
    b = back((t - t0) / .3, 1.5)
    c.save()
    c.translate(470, 944)
    c.scale(b, b)
    c.drawRRect(rrect(-362, -98, 724, 196, 26), paint(INK))
    c.drawRRect(rrect(-352, -88, 704, 176, 20), paint(0xFFF6EFD8))
    c.drawRRect(rrect(-352, -88, 704, 176, 20), paint(GRN, 7))
    nm, l1, l2 = FACT[stage]
    head = TH.FACT_LABEL + nm
    label(c, head, -326, -36, min(50, 50 * 640 / text_w(head, 50)), 0xFF1E7A3C, 'title')
    label(c, l1, -326, 14, min(36, 36 * 650 / text_w(l1, 36, 'black')), INK, 'black')
    label(c, l2, -326, 60, min(36, 36 * 650 / text_w(l2, 36, 'black')), INK, 'black')
    c.restore()


def scene_card(c, t, stage):
    sid = f'card{stage}'
    kind, acc, nm = MKIND[stage], ACC[stage], NAMES[stage]
    ts, tn = K(sid, 'stage'), K(sid, 'name')
    a = t - tn
    backdrop(c, t, stage)
    night_sky(c, t, (1790, 150, 70), 1., land=False)
    hx = 1400
    glow_circle(c, hx, 560, 760, acc, .42)
    h = {1: 760, 2: 860, 3: 900, 4: 860, 5: 940}[stage]
    sym = 'PNBRQ'[stage - 1]
    if a <= 0:                                                      # a normal white piece... with eyes
        fade = clamp((t - scene_range(sid)[0]) / .5)
        w = 520
        shade_at(c, hx, 990, w * .9)
        draw_std(c, sym, hx, 990, w, 1, fade)
        tell_eyes(c, sym, hx, 990, w, t, clamp((t - ts) / .3) * fade, stage)
    else:
        c.save()
        c.translate(hx, 950)
        c.scale(1, .3)
        for q in (0, .12):
            u = clamp((a - q) / .8)
            c.drawCircle(0, 0, 900 * eout(u), paint(alpha(mix(acc, WHITE, .5), 1 - u), 26 * (1 - u) + 1))
        c.restore()
        g = back(a / .35, 2.2)
        sq_ = 1 - .16 * math.sin(clamp((a - .16) / .3) * math.pi) if a > .16 else 1.
        draw_bug(c, kind, hx, 985, h * g, t, 1, 1 / sq_, sq_, 0, clamp(1.6 - a))
        transform_flash(c, hx, 600, 600, a)
        if a < .18: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(GLOW_L, .85 * (1 - a / .18))))
    top_slime(c, t, 8, 80)
    lines = SC.CARDS[stage]
    for i, s_ in enumerate(lines):
        n = int((t - ts - .1 - i * .75) * 42)
        if n > 0: label(c, '> ' + s_[:n], 120, 176 + i * 46, 36, 0xFF62F0A0, 'mono')
    up = 60 * eio((t - K(sid, 'fact')) / .3)
    pop_text(c, f'STAGE {stage}', 120, 430 - up, 122, GOLD, t - ts, 9, align='l', rot=-2, glow=False)
    if nm.startswith('THE '): nm = nm[4:]
    pop_text(c, 'THE', 130, 566 - up, 76, WHITE, a + .12, 9, align='l', rot=-2, glow=False)
    pop_text(c, nm, 120, 728 - up, min(210, 210 * 830 / text_w(nm, 210)), acc, a, 9, align='l', rot=-2, drips=9)
    fact_box(c, t, stage, K(sid, 'fact'))
    draw_texts(c, TEXTS[sid], t)


def scene_card6(c, t):
    tn, tsp = K('card6', 'name'), K('card6', 'silver')
    tm = {i: K('card6', 'all' if i == 5 else f'm{i}') for i in range(1, 6)}
    backdrop(c, t, 6)
    if t >= tsp - .15:                                              # Stockfish's new weapon
        a = t - tsp + .15
        tp = K('card6', 'burn')
        glow_circle(c, 1330, 560, 1000, WCOL, .4)
        avatar_fish(c, 300, 300, 560, t, mood='ok')
        for j, (x, h) in enumerate(((1060, 360), (1600, 380), (1330, 520))):
            q_ = back((a - .12 * j) / .35, 1.6)
            shade_at(c, x, 1010, h * .7)
            draw_bug(c, 'silver', x, 1010, h * q_, t, j)
        if a < .16: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(mix(WCOL, WHITE, .7), .8 * (1 - a / .16))))
        pop_text(c, WK['gets'], 960, 140, min(110, 110 * 1750 / text_w(WK['gets'], 110)), WHITE, a, 9, glow=False, rot=-1.5)
        pop_text(c, WK['title'], 960, 965, min(180, 180 * 1750 / text_w(WK['title'], 180)), WCOL, t - tp, 9, rot=-1.5)
        draw_texts(c, TEXTS['card6'], t)
        return
    night_sky(c, t, (1790, 130, 70), 1., dark=clamp((t - K('card6', 'dark', 1e9)) / .6), land=False)
    glow_circle(c, 960, 700, 1000, GOLD, .22)
    order = [(5, 960, 700), (3, 590, 560), (4, 1340, 540), (2, 250, 520), (1, 1690, 420)]
    for j, (i, x, h) in sorted(enumerate(order), key=lambda q: -q[0]):
        a = t - tm[i] + .05
        if a <= 0:
            rim_art(c, MKIND[i], x, 1010, h, .6, 0, ACC[i], 9)
            continue
        if a < .16: glow_circle(c, x, 1010 - h * .5, h, WHITE, .8 * (1 - a / .16))
        glow_circle(c, x, 1010 - h * .5, h * .6, ACC[i], .4)
        k = 1 - .14 * math.sin(clamp(a / .3) * math.pi)
        draw_bug(c, MKIND[i], x, 1010 - 40 * (1 - back(a / .25, 2)), h, t, i, 1 / k, k, act=clamp(1 - a), flip=x > 960)
        if t < tn - .15: pop_text(c, {1: 'X8', 5: 'X1'}.get(i, 'X2'), x, 1010 - h - 50, 92, ACC[i], a, tn - t, rot=-3)
    top_slime(c, t, 8, 80)
    pop_text(c, TX['final'], 960, 190, min(170, 170 * 1750 / text_w(TX['final'], 170)), GOLD, t - tn, 9, drips=12, rot=-1.5)
    draw_texts(c, TEXTS['card6'], t)


class Report:
    def __init__(s, stage):
        s.stage, s.sid = stage, f'rep{stage}'
        s.G = GAMES[stage]
        m = MARKS.get(s.sid, [])
        g = lambda key, d: next((t for t, x in m if x == key or x.startswith(key + ':')), d)
        s.a, s.z = scene_range(s.sid)
        s.got, s.lost = g('got', s.a + .8), g('lost', s.a + 1.6)
        s.gots = [t for t, x in m if x == 'got'] or [s.got]
        s.gots = [t + .13 * s.gots[:j].count(t) for j, t in enumerate(s.gots)]
        s.losts = [t for t, x in m if x == 'lost'] or [s.lost]
        s.stamp = next(((t, x[6:]) for t, x in m if x.startswith('stamp:')), None)
        s.notes = [(t, x[5:].split('|')) for t, x in m if x.startswith('note:')]
        end = s.G.sim.steps[-1][2] + 2
        s.kills = [k for k, _ in kills(s.G.sim, end, stage)]
        names = [MKIND[stage]] if stage < 6 else list(MKIND.values())
        s.dead = [u.kinds[0][1] for u in s.G.sim.u.values() if u.kinds[0][1] in names and u.died]
        s.text = parse_text(s.sid)
        s.tk = [s.gots[i] if i < len(s.gots) else s.gots[-1] + (i - len(s.gots) + 1) * .16 for i in range(len(s.kills))]
        s.dead.sort(key=list(MKIND.values()).index)
        kinds_ = list(dict.fromkeys(s.dead))
        s.td, seen = [], {}
        for j, k in enumerate(s.dead):
            n_ = seen[k] = seen.get(k, -1) + 1
            s.td.append(s.losts[min(kinds_.index(k), len(s.losts) - 1)] + .1 * (n_ if len(s.losts) > 1 else j))
        SFX.append((s.a + .05, 'whoosh'))
        SFX.extend((t, 'pop') for t in s.tk)
        SFX.extend((t, 'tick') for t in s.td)
        if s.stamp: SFX.append((s.stamp[0], 'stamp'))
        for t, _ in s.notes: SFX.append((t, 'pop'))

    def draw(s, c, t):
        won = s.G.g['won']
        bc = GRN if won else RED
        s.G.draw(c, s.a - .02 + min(.3, t - s.a), dim_text=True)
        c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(0xFF05020A, .8 * clamp((t - s.a) / .25))))
        b = back((t - s.a - .05) / .32, 1.3)
        c.save()
        c.translate(960 + 6 * math.sin(t * .9), 500 + 8 * math.sin(t * 1.3))
        c.rotate(.4 * math.sin(t * .8))
        b *= 1 + .02 * clamp((t - s.a) / 14)
        c.scale(b, b)
        glow_circle(c, 0, 0, 980, bc, .16 + .06 * math.sin(t * 2.4))
        panel(c, -700, -400, 1400, 800, bc, 34, 0xF51C110B)
        label(c, TX['report'], -640, -306, min(66, 66 * 1000 / text_w(TX['report'], 66)), WHITE, 'title')
        label(c, TX['ate'] if s.stage < 6 else TX['sf_lost'], -640, -222, 34, GRN, 'black')
        n = len(s.kills)
        sz = 140 if n <= 5 else 104 if n <= 10 else 86
        per = 8 if sz == 140 else 10 if sz == 104 else 13
        for i, sy in enumerate(s.kills):
            a = t - s.tk[i]
            if a <= 0: continue
            k = back(a / .28, 2.2) * (1 + .03 * math.sin(t * 3.4 + i))
            c.save()
            c.translate(-640 + sz / 2 + (i % per) * (sz + 16), -196 + sz / 2 + (i // per) * (sz + 10) + 4 * math.sin(t * 2.6 + i * .8))
            c.rotate(2.4 * math.sin(t * 2.1 + i))
            c.scale(k, k)
            c.drawRRect(rrect(-sz / 2, -sz / 2, sz, sz, sz * .16), paint(0xFFECEBD2))
            draw_std(c, sy, 0, sz * .39, sz * .8)
            c.restore()
        if not s.kills and t > s.got: label(c, TX['nothing'], -640, -110, 58, 0xFF9A8AA8, 'title')
        label(c, TX['lost'], -640, 88, 34, RED, 'black')
        if not s.dead and t > s.lost:
            nl = TX['none_lost'].format(who=THE[5] if s.stage == 5 else TX['every_one'])
            label(c, nl, -640, 180, min(58, 58 * 1280 / text_w(nl, 58)), GRN, 'title')
        for i, kd in enumerate(s.dead):
            a = t - s.td[i]
            if a <= 0: continue
            k = back(a / .25)
            q = min(120, 1280 / max(1, len(s.dead)) - 12)
            c.save()
            c.translate(-640 + q / 2 + i * (q + 12), 178)
            c.scale(k * q / 108, k * q / 108)
            c.drawRRect(rrect(-54, -62, 108, 124, 18), paint(0xFF2E1A20))
            draw_bug(c, kd, 0, 54, 104, t, i)
            for sx in (-1, 1): c.drawLine(-34 * sx, -40, 34 * sx, 40, paint(0xDDFF4A5A, 9))
            c.restore()
        for i, (tn, f) in enumerate(s.notes):
            te = s.notes[i + 1][0] if i + 1 < len(s.notes) else 1e9
            if tn <= t < te:
                sz2 = min(68, 68 * 1260 / text_w(f[0], 68))
                pop_text(c, f[0], 0, 322, sz2, COL[f[1]] if len(f) > 1 else GOLD, t - tn, te - t, glow=False, rot=-1)
        c.restore()
        if s.stamp: stamp(c, s.stamp[1], 1390, 300 if len(s.kills) <= 6 else 190, 112 if len(s.kills) <= 6 else 84, bc, t - s.stamp[0], -10 if len(s.kills) <= 6 else -5)
        draw_texts(c, s.text, t)


def subscribe_button(c, x, y, t, tin, tpress):
    k = back((t - tin) / .35, 1.7)
    if t <= tin: return
    pr = 1 - .08 * math.sin(clamp((t - tpress + .12) / .25) * math.pi)
    on = t > tpress
    c.save()
    c.translate(x, y)
    c.scale(k * pr, k * pr)
    c.drawRRect(rrect(-290, -72, 580, 144, 72), paint(INK))
    c.drawRRect(rrect(-278, -60, 556, 120, 60), paint(0xFF4A3A58 if on else 0xFFFF3347))
    sb = TX['subscribed'] if on else TX['subscribe']
    label(c, sb, 0, 24, min(68, 68 * 500 / text_w(sb, 68)), WHITE, 'title', 'c')
    c.restore()


def scene_cta(c, t):
    a0, _ = scene_range('cta')
    backdrop(c, t, 1)
    night_sky(c, t, (1500, 200, 110), 1., land=False)
    for i, x, h in ((4, 1130, 420), (5, 1620, 600)): rim_art(c, MKIND[i], x, 1060, h, .9, 0, ACC[i], 12 + 4 * math.sin(t * 4 + i), 1)
    im = art(TH.HOST.get('image', 'host'))
    h = 900
    w = h * im.width() / im.height()
    k = back((t - a0 - .1) / .4, 1.2)
    c.drawImageRect(im, skia.Rect.MakeXYWH(60, H + 40 - h * k + 8 * math.sin(t * 5), w, h), SMP)
    top_slime(c, t)
    subscribe_button(c, 1260, 330, t, K('cta', 'sub') - .2, K('cta', 'sub') + 1.5)
    draw_texts(c, TEXTS['cta'], t)


def scene_outro(c, t):
    backdrop(c, t, 6)
    night_sky(c, t, (960, 220, 120), 1., land=False)
    top_slime(c, t, 8, 80)
    tq = K('outro', 'which')
    if t < tq + .06:
        a0 = scene_range('outro')[0]
        for j, (i, x, h) in enumerate(((2, 270, 430), (4, 1640, 440), (3, 610, 540), (1, 1290, 380), (5, 960, 640))):
            hop = abs(math.sin(t * 4.4 + j * 1.1)) * 46
            c.drawOval(skia.Rect.MakeXYWH(x - 120, 985, 240, 34), paint(0x70000000, 0, 8))
            glow_circle(c, x, 1000 - h * .5, h * .6, ACC[i], .35)
            draw_bug(c, MKIND[i], x, 1005 - hop, h, t, i, flip=x > 960)
        celebrate(c, t, t - a0 + .6)
        pop_text(c, TX['won'], 960, 190, min(150, 150 * 1750 / text_w(TX['won'], 150)), GOLD, t - a0 - .25, tq + .1 - t, drips=10, rot=-1.5)
        return
    pop_text(c, TX['best'], 960, 175, min(100, 100 * 1750 / text_w(TX['best'], 100)), GOLD, t - tq, 9, drips=8, rot=-1.5)
    for i in range(1, 6):
        a = t - tq - .02 - (i - 1) * .07
        if a <= 0: continue
        k = back(a / .3, 1.6) * .92
        sn = t - K('outro', f'n{i}', -9)
        if 0 <= sn < .8: k *= 1 + .16 * math.sin(clamp(sn / .5) * math.pi)
        x = 200 + (i - 1) * 380
        nm, kd = NAMES[i], MKIND[i]
        c.save()
        c.translate(x, 560 + 8 * math.sin(t * 2 + i))
        c.scale(k, k)
        c.drawRRect(rrect(-175, -250, 350, 500, 28), paint(INK))
        c.drawRRect(rrect(-167, -242, 334, 484, 24), paint(0xFF1E1830))
        c.drawRRect(rrect(-167, -242, 334, 484, 24), paint(ACC[i], 6))
        glow_circle(c, 0, 0, 170, ACC[i], .4)
        draw_bug(c, kd, 0, 150, ARTH[i], t, i)
        label(c, nm, 0, 214, min(48, 48 * 300 / text_w(nm, 48)), WHITE, 'title', 'c')
        c.drawCircle(-130, -206, 30, paint(ACC[i]))
        label(c, str(i), -130, -192, 40, INK, 'title', 'c')
        c.restore()
    subscribe_button(c, 960, 945, t, K('outro', 'sub') - .2, K('outro', 'sub') + .9)
    draw_texts(c, TEXTS['outro'], t)
    ts = K('outro', 'growl', 1e9)
    if t > ts - .45:
        c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(0xFF070304, .95 * clamp((t - ts + .45) / .3))))
        night_sky(c, t, (960, 200, 120), clamp((t - ts) / 1.), dark=1., land=True) if t > ts else None
        for j, (x, y, r) in enumerate(((960, 520, 70), (420, 470, 46), (1500, 500, 52), (640, 800, 40), (1290, 790, 46))):
            a = t - ts - .4 - .17 * j
            if a > 0:
                for sx in (-1, 1): artkit.eye(c, x + sx * r * 1.22, y, r * back(a / .25, 1.6), (-.3 * math.cos((t - ts) * 2.2), .1), .6, -sx, 1., artkit.blink_at(t, j))
    if t > TOTAL - .9: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(0xFF000000, (t - TOTAL + .9) / .85)))


# ------------------------------------------------------------------ put it together
TEXTS, GAMES, DEMOV, REPS = {}, {}, {}, {}
for sid in ORDER:
    if sid == 'intro': setup_intro()
    elif sid.startswith('game'): GAMES[int(sid[4:])] = Game(int(sid[4:]))
    elif sid.startswith('pow'): DEMOV[int(sid[3:])] = Demo(int(sid[3:]))
    elif sid.startswith('rep'): pass
    else: TEXTS[sid] = parse_text(sid)
for sid in ORDER:
    if sid.startswith('rep'): REPS[int(sid[3:])] = Report(int(sid[3:]))
    if sid.startswith('card'):
        n = sid[4:]
        SFX.append((K(sid, 'name'), 'reveal', int(n)))
        SFX.append((K(sid, 'stage' if n != '6' else 'all'), 'impact'))
        if n != '6': SFX.append((K(sid, 'fact'), 'pop'))
SFX += [(K('card6', 'silver') - .1, 'impact'), (K('card6', 'burn') - .1, 'shine'), (K('card6', 'burn') + .3, 'growl')]
CUTS = [(sid, cut_time(sid)) for sid in ORDER if sid in WIPES]
SFX += [(t, 'wipe') for _, t in CUTS]
SFX.append((K('rules', 'monster'), 'transform'))
SFX.append((K('rules', 'third'), 'powerturn'))
SFX.append((K('rules', 'final'), 'reveal', 6))
SFX += [(K('rules', q_), 'pop') for q_ in ('king', 'pawns', 'newest')]
for sid, n, dl in (('cta', 'sub', 1.5), ('outro', 'sub', .9)): SFX.append((K(sid, n) + dl, 'ding'))
SFX += [(K('card6', m_), 'stomp') for m_ in ('m1', 'm2', 'm3', 'm4', 'all')]
SFX += [(K('outro', f'n{i}'), 'pop') for i in range(1, 6)]
SFX += [(K('outro', 'growl', TOTAL) - .3, 'roar'), (K('outro', 'growl', TOTAL) + .7, 'growl')]; SFX.sort(key=lambda a: a[0])
BOUNDS = [(sid, *scene_range(sid)) for sid in ORDER]


def frame(c, t):
    c.clear(0xFF000000)
    sid = next((s for s, a, z in BOUNDS if a <= t < z), ORDER[-1])
    c.save()
    if sid == 'intro': scene_intro(c, t)
    elif sid == 'rules': scene_rules(c, t)
    elif sid == 'card6': scene_card6(c, t)
    elif sid.startswith('card'): scene_card(c, t, int(sid[4:]))
    elif sid.startswith('pow'): DEMOV[int(sid[3:])].draw(c, t)
    elif sid.startswith('game'): GAMES[int(sid[4:])].draw(c, t)
    elif sid.startswith('rep'): REPS[int(sid[3:])].draw(c, t)
    elif sid == 'cta': scene_cta(c, t)
    else: scene_outro(c, t)
    c.restore()
    for _, tc in CUTS: slime_wipe(c, t, tc)
    if t < .35: c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(0xFF000000, 1 - t / .35)))
    post(c, t, .42, .045)


def render_range(a):
    """one 2-second part; returns an error text instead of stopping everything when Windows has no memory to give"""
    try: return render_part(a)
    except Exception as e: return f'! {a[2]}: {type(e).__name__} {str(e)[:80]}'


def render_part(a):
    i0, i1, out = a
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '2', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        frame(c, i / FPS)
        p.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError('ffmpeg failed')
    os.replace(out + '.tmp.mp4', out)
    return out


def snap(t):
    """one frame as an RGB numpy array"""
    surf = skia.Surface(W, H)
    frame(surf.getCanvas(), t)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]


def beats(sid, most=20):
    """times worth looking at in one scene: its start and every marker (a bit after it, so the effect is visible)"""
    a, z = scene_range(sid)
    ts = [(a + .35, 'start')]
    for t, m in MARKS.get(sid, []):
        if not (m.startswith(('k:', 't:', 'z:', 'plan', 'got', 'lost', 'stamp', 'note')) or re.fullmatch(r's\d+!?([+-][\d.]+)?', m)): continue
        tt = min(z - .05, t + (.55 if m.startswith('k:') else .4))
        if tt - ts[-1][0] > .5: ts.append((tt, m.split('|')[0][:26]))
    ts.append((z - .6, 'end'))
    if len(ts) > most:
        step = (len(ts) - 1) / (most - 1)
        ts = [ts[round(i * step)] for i in range(most)]
    return ts


def sheet_job(a):
    import cv2, numpy as np
    sid, outdir = a
    try:
        ts = beats(sid)
        cols, tw, th = 4, 480, 270
        rows = (len(ts) + cols - 1) // cols
        img = np.full((rows * (th + 34), cols * tw, 3), 24, np.uint8)
        for i, (t, m) in enumerate(ts):
            fr = cv2.resize(snap(t), (tw, th), interpolation=cv2.INTER_AREA)
            r_, c_ = divmod(i, cols)
            y, x = r_ * (th + 34), c_ * tw
            img[y + 34:y + 34 + th, x:x + tw] = fr
            cv2.putText(img, f'{sid} {t:6.2f}s {m}', (x + 6, y + 24), cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 1, cv2.LINE_AA)
        path = os.path.join(outdir, f'sheet_{ORDER.index(sid):02d}_{sid}.jpg')
        cv2.imwrite(path, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 86])
        return path
    except Exception as e: return f'! {sid}: {type(e).__name__} {e}'


def join(paths, out):
    lst = out + '.txt'
    with open(lst, 'w') as f:
        for p in paths: f.write(f"file '{os.path.abspath(p).replace(os.sep, '/')}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
    os.remove(lst)


if __name__ == '__main__':
    from multiprocessing import Pool
    import time
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if cmd == 'check':
        print(f"total {TOTAL:.1f}s, {len(ORDER)} scenes, {len(SFX)} sound cues, {len(WARN)} warnings")
        for w in WARN: print('  !', w)
    elif cmd == 'sheet':
        outdir = sys.argv[2] if len(sys.argv) > 2 else 'qa/sheet'
        os.makedirs(outdir, exist_ok=True)
        want = sys.argv[3:] or ORDER
        bad = [s for s in want if s not in ORDER]
        if bad: sys.exit(f'unknown scene(s) {bad}; scenes: {" ".join(ORDER)}')
        with Pool(min(len(want), int(os.environ.get('WORKERS', 6)))) as pool:
            for o in pool.imap_unordered(sheet_job, [(s, outdir) for s in want]): print(o, flush=True)
    elif cmd == 'stills':
        import cv2
        outdir = sys.argv[2]
        os.makedirs(outdir, exist_ok=True)
        for a in sys.argv[3:]:
            path = os.path.join(outdir, f'still_{float(a):07.2f}.jpg')
            cv2.imwrite(path, cv2.cvtColor(snap(float(a)), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
            print(path)
    elif cmd in ('full', 'range'):
        os.makedirs('out/parts', exist_ok=True)
        n, step = int(TOTAL * FPS), 60
        jobs = [(i, min(n, i + step), f'out/parts/{i:06d}.mp4') for i in range(0, n, step)]
        if cmd == 'range':
            a, b = float(sys.argv[2]) * FPS, float(sys.argv[3]) * FPS
            jobs = [j for j in jobs if j[1] > a and j[0] < b]
        elif len(sys.argv) > 2 and sys.argv[2] == 'resume': jobs = [j for j in jobs if not os.path.exists(j[2])]
        nw = int(os.environ.get('WORKERS', 5))
        todo, total, done = jobs, len(jobs), 0
        for attempt in range(6):
            failed = []
            # a fresh process every 12 parts keeps memory from building up
            with Pool(max(1, min(len(todo), nw - attempt)), maxtasksperchild=12) as pool:
                for o in pool.imap_unordered(render_range, todo):
                    if o.startswith('!'):
                        failed.append(o)
                        if len(failed) < 4: print(o, flush=True)
                    else:
                        done += 1
                        if done % 20 == 0 or done == total: print(done, '/', total, flush=True)
            bad = {o[2:].split(': ')[0] for o in failed}
            todo = [j for j in todo if j[2] in bad]
            if not todo: break
            print(len(todo), 'parts will be tried again with', max(1, nw - attempt - 1), 'workers', flush=True)
            time.sleep(8)
        if cmd == 'range':
            join([j[2] for j in jobs], 'out/range.mp4')
            json.dump(dict(start=jobs[0][0] / FPS, end=jobs[-1][1] / FPS), open('out/range.json', 'w'))
            print(f'out/range.mp4  ({jobs[0][0] / FPS:.1f}s to {jobs[-1][1] / FPS:.1f}s)')
        else:
            missing = [j for j in [(i, 0, f'out/parts/{i:06d}.mp4') for i in range(0, n, step)] if not os.path.exists(j[2])]
            if missing: print('parts still to render:', len(missing), '(python render.py full resume)')
            else:
                join([f'out/parts/{i:06d}.mp4' for i in range(0, n, step)], 'out/silent.mp4')
                print('joined', n, 'frames into out/silent.mp4')
    else: sys.exit(__doc__)
