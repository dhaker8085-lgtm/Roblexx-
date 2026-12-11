"""game/pick.py - replays a found game with real Stockfish. Only if every move, evaluation and board is identical is it
saved as game/gameSTAGE.json (the file render.py, script.py and make_upload.py read).
  python game/pick.py STAGE w|l SEED     replay + save one game from game/bestSTAGE{w|l}.json, print its numbered steps
  python game/pick.py STAGE              print the numbered steps of the saved game/gameSTAGE.json (for writing scripts)
Both also write game/moves_STAGE.txt (the same numbered list, read by the script writer).
'tried' in the saved game counts every game searched for this stage (wins and losses)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chess
import find
from rules import State


def describe(v):
    q, t = chess.square_name, v['type']
    if t == 'lunge': return f"LUNGE {q(v['frm'])}-{q(v['to'])}"
    if t == 'hunt': return 'HUNT ' + '-'.join(q(z) for z in v['path']) + f" ({v['bites']} bites)"
    if t == 'howl': return 'HOWL froze ' + ','.join(y[2] + q(y[0]) for y in v['victims'])
    if t == 'rampage': return 'RAMPAGE ' + '-'.join(q(z) for z in v['path'])
    if t == 'bite': return f"BITE {v['sym']}{q(v['to'])} " + ('TURNED' if v['turned'] else 'weakness, eaten')
    if t == 'burn': return f"BURNED by the weakness at {q(v['sq'])}"
    if t == 'brave': return f"freeze broken at {q(v['sq'])}"
    if t == 'turn': return 'POWER TURN' if v['full'] else ''
    if t == 'promote': return 'promote ' + v['sym']
    if t == 'capture': return f"x {v['sym']}{q(v['sq'])}"
    return t


def steps(log):
    """numbered steps s0, s1 ... as used by the {s:N} markers of the scripts"""
    out = []
    for n, e in enumerate(log):
        x = [y for y in (describe(v) for v in e['events'] if v['type'] != 'move') if y]
        out.append(f"  s{n:<2} {'me' if e['side'] == 'w' else 'SF'}  {e['arg']:<14} {str(e['san'] or ''):<8} "
                   f"{'' if e['side'] == 'w' else e.get('eval')}  {'; '.join(x)}")
    return '\n'.join(out)


def verify(stage, end, seed, write=True, quiet=False):
    """replay one game of game/best{stage}{end}.json; returns the game dict if Stockfish repeated it exactly, else None"""
    g = next(x for x in json.load(open(os.path.join(HERE, f'best{stage}{end}.json')))['games'] if x['seed'] == seed)
    s, log, ok = State(stage), [], True
    for n, e in enumerate(g['log']):
        if e['side'] == 'w': r = s.white((e['kind'], e['arg']))
        else:
            r = find.real_black(s)
            if not r or r['arg'] != e['arg'] or r.get('eval') != e.get('eval'):
                if not quiet: print('DIFFERENT at step', n, e['san'], 'now', r and r['san'])
                ok = False
                break
        s.check()
        if r['fen'] != e['fen'] or json.loads(json.dumps(r['events'])) != e['events']:
            if not quiet: print('board or events differ at step', n)
            ok = False
            break
        for k in ('win', 'mate'):
            if k in e: r[k] = e[k]
        log.append(r)
    if ok:
        ok = s.result_after_white() == 'win' if g['won'] else s.lost()
        if not quiet: print('ending confirmed by the rules:', ok, '| real chess checkmate:', s.b.is_checkmate())
    if not quiet: print(f"stage {stage} seed {seed}: {len(log)} steps, Stockfish repeated every move: {ok}")
    if not ok: return None
    tried = sum(json.load(open(os.path.join(HERE, f'best{stage}{x}.json')))['tried']
                for x in 'wl' if os.path.exists(os.path.join(HERE, f'best{stage}{x}.json')))
    game = dict(stage=stage, seed=seed, won=g['won'], moves=g['moves'], tried=tried, log=log)
    if write:
        json.dump(game, open(os.path.join(HERE, f'game{stage}.json'), 'w'))
        write_moves(game)
    return game


def write_moves(g):
    """game/moves_N.txt: the readable numbered move list the script writer uses ({s:N} markers)"""
    head = (f"STAGE {g['stage']}: I {'WON' if g['won'] else 'LOST'} in {g['moves']} moves ({g['tried']} games searched, seed {g['seed']})\n"
            "step | who (me = my monsters, SF = Stockfish) | move | SAN | Stockfish eval in centipawns (+ = good for me, - = good for Stockfish) | what happened\n")
    open(os.path.join(HERE, f"moves_{g['stage']}.txt"), 'w', encoding='utf8').write(head + steps(g['log']) + '\n')


if __name__ == '__main__':
    stage = int(sys.argv[1])
    if len(sys.argv) == 2:
        g = json.load(open(os.path.join(HERE, f'game{stage}.json')))
        print(f"stage {stage}: {'WON' if g['won'] else 'LOST'} in {g['moves']} moves, {g['tried']} games tried")
        print(steps(g['log']))
        write_moves(g)
    else:
        g = verify(stage, sys.argv[2], int(sys.argv[3]))
        find.close()
        if g: print(steps(g['log']))
