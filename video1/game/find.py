"""game/find.py - plays many games of the monster rules against real Stockfish and keeps the best stories.
  python game/find.py STAGE SECONDS [SHOW] [w|l]
w = games I win, l = games I lose. Stockfish gets a normal position, a fixed node count and a clean hash for every real
move, so each game can be replayed (game/pick.py). Every round (max 5 minutes) is merged into game/best{STAGE}{w|l}.json
(best 40 games, games tried, seconds searched), so an interruption never loses finished rounds.
Usually you run game/search_all.py instead, which does all 6 stages with the right ending and picks the games.
WORKERS (env) = parallel processes (default: CPU count - 2).
STOCKFISH (env) = path of the Stockfish executable. If unset: WORKSPACE/stockfish/**/stockfish*.exe (WORKSPACE = the
folder that holds the video folder), then 'stockfish' on PATH."""
import glob, json, os, random, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess, chess.engine
from multiprocessing import Pool
from rules import State


def find_stockfish():
    """1) env STOCKFISH  2) WORKSPACE/stockfish/**/stockfish*.exe (WORKSPACE = the folder that holds the video folder;
    on Linux/Mac stockfish* without .exe)  3) 'stockfish' on PATH"""
    p = os.environ.get('STOCKFISH')
    if p and os.path.isfile(p): return p
    ws = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))    # game -> video folder -> WORKSPACE
    pat = 'stockfish*.exe' if os.name == 'nt' else 'stockfish*'
    for f in sorted(glob.glob(os.path.join(ws, 'stockfish', '**', pat), recursive=True)):
        if os.path.isfile(f) and (os.name == 'nt' or os.access(f, os.X_OK)): return f
    w = shutil.which('stockfish')
    if w: return w
    sys.exit('Stockfish not found: set the STOCKFISH environment variable to the Stockfish program, or unpack it into '
             'WORKSPACE/stockfish/ (the folder next to the video folders), or put "stockfish" on PATH (see README_ENGINE.md)')


SF = None
NODES, QUICK = 60000, 2500
VAL = dict(p=1, n=3, b=3.3, r=5, q=9, k=0)
MAXLEN = {1: 22, 2: 21, 3: 21, 4: 21, 5: 23, 6: 26}
IDEAL = {1: 13, 2: 13, 3: 13, 4: 14, 5: 15, 6: 18}
POWER = {1: 'lunge', 2: 'hunt', 3: 'howl', 4: 'rampage', 5: 'bite'}
WV = dict(pup=1, prowler=3, howler=3.3, brute=5, alpha=9)
ENG = None


def eng():
    global ENG, SF
    if ENG is None:
        SF = SF or find_stockfish()
        ENG = chess.engine.SimpleEngine.popen_uci(SF)
        ENG.configure({'Threads': 1, 'Hash': 16})
    return ENG


def close():
    global ENG
    try: ENG.quit()
    except Exception: pass
    ENG = None


def cp(score): return max(-3000, min(3000, score.white().score(mate_score=3200)))


def real_black(s, nodes=NODES):
    """Stockfish's real move. Stuck pieces can't move, so they are left out of its choices."""
    ms, ev, m = s.black_moves(), None, None
    if ms:
        r = eng().play(s.b, chess.engine.Limit(nodes=nodes), game=object(), info=chess.engine.INFO_SCORE, root_moves=ms)
        m = r.move
        sc = r.info.get('score')
        ev = sc.white().score(mate_score=10000) if sc else None
    frozen = {sq for sq, u in s.units.items() if u.stuck and not s.b.color_at(sq)}
    want = None
    if frozen and m is not None:      # what Stockfish would have played without the fear
        w = eng().play(s.b, chess.engine.Limit(nodes=nodes), game=object()).move
        if w != m and w.from_square in frozen: want = w.uci()
    out = s.black(m)
    if out:
        out['eval'] = ev
        if want: out['wanted'] = want
    return out


def flash(e):
    """how exciting one turn is (good for the monsters = plus)"""
    v = 0.
    caps = [VAL[y['sym'].lower()] for y in e['events'] if y['type'] == 'capture' and y['sym'].islower()]
    for x in e['events']:
        t = x['type']
        if t == 'lunge': v += 1.2 + .5 * sum(caps)
        elif t == 'hunt': v += 1.5 + .5 * sum(caps) + 2.5 * (x['bites'] > 2)
        elif t == 'howl':
            k = [VAL[y[2]] for y in x['victims']]
            v += .8 + .35 * sum(k) + 1.2 * max(0, len(k) - 1)
        elif t == 'rampage': v += 1.5 + .5 * sum(caps) + 2. * (len(x['path']) > 3)
        elif t == 'bite': v += (2.5 + 1.3 * VAL[x['sym'].lower()]) if x['turned'] else 0
        elif t == 'burn': v -= 2.5
        elif t == 'capture' and x['sym'].islower(): v += .8 * VAL[x['sym']]
    return v


def potential(s):
    """how much my monsters could do on the coming power turn (0 if it is not one)"""
    if not s.power_turn(): return 0.
    best = 0.
    for o in s.options():
        if o[0] == 'move': continue
        sq = [chess.parse_square(z) for z in o[1].split('-')]
        if o[0] == 'howl': val = .5 * len(s._howl(sq[0]))
        elif o[0] == 'bite': val = 1.2 * VAL[s.b.piece_at(sq[1]).symbol().lower()]
        elif o[0] == 'rampage': val = sum(VAL[s.b.piece_at(z).symbol().lower()] for z in next(e for zz, e in s._rampages(sq[0]) if zz == sq[1]))
        else: val = sum(VAL[s.b.piece_at(z).symbol().lower()] for z in sq[1:])
        best = max(best, val)
    return best


def play(stage, seed, want):
    rnd = random.Random(seed)
    s, log = State(stage), []
    # how much I care about the normal evaluation (losses still look like real chess)
    ew = rnd.choice((.004, .006, .008, .012) if stage == 6 else (.008, .012, .016)) if want else rnd.choice((.004, .006, .009))
    noise = rnd.uniform(.3, 1.2) if want else rnd.uniform(.6, 2.4)
    main = None
    for ply in range(MAXLEN[stage]):
        opts = s.options()
        rnd.shuffle(opts)
        special = [o for o in opts if o[0] != 'move']
        rest = [o for o in opts if o[0] == 'move']
        kind = lambda o: s.units[chess.parse_square(o[1][:2])].kind
        caps = [o for o in rest if s.b.piece_at(chess.parse_square(o[1][2:4]))]
        power = [o for o in rest if o not in caps and (kind(o) == main)]
        plain = [o for o in rest if o not in caps and o not in power]
        cand = special[:14] + caps + power[:12] + plain[:(22 if want else 13)]
        best = None
        for o in cand:
            c = s.copy()
            e = c.white(o)
            if not e: continue
            if c.result_after_white() == 'win':
                v = 60 + rnd.random() if want and ply >= 8 else (25 if want else -80)
            elif c.b.is_game_over(): continue
            else:
                v = flash(e)
                ms = c.black_moves()
                if ms:
                    info = eng().analyse(c.b, chess.engine.Limit(nodes=QUICK), root_moves=ms)
                    if not info.get('pv'): continue
                    r = c.black(info['pv'][0])
                    if not r: continue
                    v += .8 * flash(r)
                    if c.b.is_game_over():
                        if not c.b.is_check(): continue
                    elif False: info = eng().analyse(c.b, chess.engine.Limit(nodes=QUICK))
                    v += cp(info['score']) * ew
                    v += .35 * potential(c)

                    if c.lost(): v -= 60 if want or ply < 9 else -6
                else: v += 1
            v += rnd.gauss(0, noise)
            if best is None or v > best[0]: best = (v, o)
        if not best: return None
        e = s.white(best[1])
        log.append(e)
        if s.result_after_white() == 'win':
            e['win'] = True
            return finish(stage, seed, log, True) if want else None
        if s.b.is_game_over(): return None
        r = real_black(s)
        if not r: return None
        log.append(r)
        if s.lost():
            r['mate'] = True
            return None if want else finish(stage, seed, log, False)
        if s.b.is_stalemate() or s.b.is_insufficient_material(): return None
    return None


def stats(log):
    st = dict(lunge=0, lungeval=0., hunt=0, huntval=0., maxbites=0, howl=0, howlfroze=0, howlmax=0, rampage=0, rampageval=0., rampmax=0,
              bite=0, biteval=0., burn=0, brave=0, promo=0, qpower=0, howlval=0., wanted=0)
    for e in log:
        st['wanted'] += 'wanted' in e
        caps = [y['sym'] for y in e['events'] if y['type'] == 'capture' and y['sym'].islower()]
        for x in e['events']:
            t = x['type']
            if t == 'lunge':
                st['lunge'] += 1
                st['lungeval'] += sum(VAL[y] for y in caps)
                st['qpower'] += 'q' in caps
            elif t == 'hunt':
                st['hunt'] += 1
                st['huntval'] += sum(VAL[y] for y in caps)
                st['maxbites'] = max(st['maxbites'], x['bites'])
                st['qpower'] += 'q' in caps
            elif t == 'howl':
                k = [y[2] for y in x['victims']]
                st['howl'] += 1
                st['howlfroze'] += len(k)
                st['howlmax'] = max(st['howlmax'], len(k))
                st['howlval'] += sum(VAL[y] for y in k)
                st['qpower'] += 'q' in k
            elif t == 'rampage':
                st['rampage'] += 1
                st['rampageval'] += sum(VAL[y] for y in caps)
                st['rampmax'] = max(st['rampmax'], len(x['path']) - 1)
                st['qpower'] += 'q' in caps
            elif t == 'bite' and x['turned']:
                st['bite'] += 1
                st['biteval'] += VAL[x['sym'].lower()]
                st['qpower'] += x['sym'] == 'q'
            elif t == 'burn': st['burn'] += 1
            elif t == 'brave': st['brave'] += 1
            elif t == 'promote': st['promo'] += x['sym'] == 'Q'
    st['powers'] = sum(st[x] > 0 for x in POWER.values())
    ev = [e['eval'] for i, e in enumerate(log) if e['side'] == 'b' and e.get('eval') is not None and i > 7]
    st['low'], st['high'] = min(ev, default=0), max(ev, default=0)
    st['under'] = sum(x < -120 for x in ev)                                     # Stockfish moves with Stockfish clearly ahead
    st['dip'] = min((max(a, b) for a, b in zip(ev, ev[1:])), default=0)         # lowest score that held for two moves in a row
    return st


def finish(stage, seed, log, won):
    st = stats(log)
    n = len([e for e in log if e['side'] == 'w'])
    sc = 5 * min(1, st['qpower']) - .7 * abs(n - IDEAL[stage])
    swing = min(8, max(0, st['high']) / 120) if not won else min(10, max(0, -st['low']) / 90)      # a lead that is lost, or a comeback
    sc += swing
    if stage == 1: sc += 3 * min(4, st['lunge']) + .6 * min(16, st['lungeval'])
    if stage == 2: sc += 3 * min(4, st['hunt']) + 3 * min(1, max(0, st['maxbites'] - 2)) + .6 * min(18, st['huntval'])
    if stage == 3: sc += 3 * min(3, st['howl']) + .6 * min(20, st['howlval']) + 3 * min(2, st['wanted']) + 2 * min(2, max(0, st['howlmax'] - 2)) + 1.5 * min(2, st['brave'])
    if stage == 4: sc += 3.5 * min(3, st['rampage']) + .5 * min(20, st['rampageval']) + 3 * min(1, max(0, st['rampmax'] - 2))
    if stage == 5: sc += 3 * min(3, st['bite']) + .5 * min(20, st['biteval'])
    if stage == 6:
        sc += 7 * st['powers'] + 8 * (st['powers'] == 5) + 1.2 * min(3, st['lunge']) + 1.5 * min(2, st['hunt']) + 1.5 * min(2, st['howl'])
        sc += 1.5 * min(2, st['rampage']) + 2 * min(2, st['bite']) + 4 * min(1, st['burn']) - 2 * max(0, st['burn'] - 2)
        if won: sc += 6 * (st['low'] < 60) + 2.5 * min(7, st['under']) + min(10, max(0, -st['dip']) / 60)
    return dict(stage=stage, seed=seed, won=won, moves=n, score=round(sc, 2), stats=st, log=log)


def batch(a):
    stage, start, secs, want = a
    t, out, n, err, k = time.time(), [], 0, 0, start
    while time.time() - t < secs:
        k += 1
        n += 1
        try: g = play(stage, k, want)
        except Exception as ex:
            err += 1
            if err < 2: print('engine/rules problem:', type(ex).__name__, str(ex)[:150], flush=True)
            close()
            continue
        if g: out = sorted(out + [g], key=lambda g: -g['score'])[:10]
    close()
    return out, n, err


def line(g):
    q = chess.square_name
    L = f"seed {g['seed']} score {g['score']} moves {g['moves']} won {g['won']} " + str({k: round(v, 1) for k, v in g['stats'].items() if v})
    i = 0
    for e in g['log']:
        if e['side'] == 'w':
            i += 1
            L += f"\n  {i:2d}. {e['san'] if e['kind'] == 'move' else e['kind'].upper() + ' ' + e['arg']}"
        else: L += f"   | {e['san']} [{e.get('eval')}]" + (f" (wanted {e['wanted']})" if 'wanted' in e else '')
        for x in e['events']:
            t = x['type']
            caps = [y['sym'] + '@' + q(y['sq']) for y in e['events'] if y['type'] == 'capture' and y['sym'].islower()]
            if t == 'lunge': L += f"  *LUNGE eats {caps}*"
            if t == 'hunt': L += f"  *HUNT {'-'.join(q(z) for z in x['path'])} eats {caps}*"
            if t == 'howl': L += f"  *HOWL freezes {[y[2] + '@' + q(y[0]) for y in x['victims']]}*"
            if t == 'rampage': L += f"  *RAMPAGE eats {caps}*"
            if t == 'bite': L += f"  *BITE {x['sym']}@{q(x['to'])} {'TURNED' if x['turned'] else 'silver'}*"
            if t == 'burn': L += f"  *BURN {q(x['sq'])}*"
            if t == 'brave': L += f"  *freeze broken*"
            if t == 'promote': L += f"  *PROMOTE {x['sym']}*"
    return L


def merge(path, games, tried, secs=0):
    cur = json.load(open(path)) if os.path.exists(path) else dict(tried=0, games=[])
    have = {g['seed'] for g in cur['games']}
    cur['games'] = sorted(cur['games'] + [g for g in games if g['seed'] not in have], key=lambda g: -g['score'])[:40]
    cur['tried'] += tried
    cur['secs'] = cur.get('secs', 0) + secs
    json.dump(cur, open(path + '.tmp', 'w'))
    os.replace(path + '.tmp', path)
    return cur


def search(stage, secs, want, show=3, workers=None):
    """search for secs seconds in rounds of max 300 s; returns the merged best file"""
    nw = workers or int(os.environ.get('WORKERS', max(1, (os.cpu_count() or 4) - 2)))
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"best{stage}{'w' if want else 'l'}.json")
    left, rnd, cur = secs, 0, None
    while left > 0:
        part = min(left, 300)
        base = (int(time.time()) % 2000000) * 1000 + random.randrange(1000)
        t0 = time.time()
        with Pool(nw) as p: rs = p.map(batch, [(stage, base + w * 1000003, part, want) for w in range(nw)])
        left -= part
        rnd += 1
        cur = merge(path, [g for r in rs for g in r[0]], sum(r[1] for r in rs), round(time.time() - t0))
        print(f"STAGE {stage} {'WIN' if want else 'LOSS'} round {rnd}: {sum(r[1] for r in rs)} games ({cur['tried']} in all), {sum(r[2] for r in rs)} errors, "
              f"{sum(len(r[0]) for r in rs)} with the right ending, best score {cur['games'][0]['score'] if cur['games'] else '-'}", flush=True)
    for g in (cur['games'][:show] if cur else []): print(line(g))
    return cur


if __name__ == '__main__':
    stage, secs = int(sys.argv[1]), int(sys.argv[2])
    show = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    want = (sys.argv[4] if len(sys.argv) > 4 else 'w') == 'w'
    search(stage, secs, want, show)
