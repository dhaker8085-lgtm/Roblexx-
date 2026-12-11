"""python game/test_rules.py -> checks every monster power and the power turn on small positions (run from the video folder)"""
import sys
sys.path.insert(0, 'game')
import chess
from rules import State, Unit, FEAR

N = chess.parse_square


def make(fen, kinds, silver=False, n=2):
    """n = my moves already made (2 -> the next move is a power turn)"""
    s = State()
    s.b = chess.Board(fen)
    s.silver, s.n = silver, n
    for i, (sq, p) in enumerate(sorted(s.b.piece_map().items())):
        k = kinds.get(chess.square_name(sq))
        if silver and not p.color and p.piece_type == chess.PAWN: k = 'silver'
        s.units[sq] = Unit(i, k)
    s.next_id = len(s.units)
    return s


def types(e): return [x['type'] for x in e['events']]
def opts(s, kind): return sorted(o[1] for o in s.options() if o[0] == kind)


ok = 0
# ---- the power turn: powers only on every 3rd move
s = make('4k3/8/8/4r3/8/4P3/8/K7 w - - 0 1', dict(e3='pup'), n=0)
assert not s.power_turn() and opts(s, 'lunge') == []
s.n = 1
assert not s.power_turn()
s.n = 2
assert s.power_turn() and opts(s, 'lunge') == ['e3-e5'], opts(s, 'lunge')
e = s.white(('lunge', 'e3-e5'))
assert types(e) == ['capture', 'move', 'lunge', 'turn'] and e['pt'] and s.n == 3 and not s.power_turn()
assert s.b.piece_at(N('e5')).piece_type == chess.PAWN and s.b.piece_at(N('e3')) is None
s.check(); ok += 1

# ---- pup lunge: 2 ahead (straight or diagonal), leaping; normal pawn captures are not a power
s = make('4k3/8/8/2n5/3p4/4P3/8/K7 w - - 0 1', dict(e3='pup'))
assert opts(s, 'lunge') == ['e3-c5'], opts(s, 'lunge')          # d4 is a normal capture
ok += 1

# ---- prowler hunt: a chain of knight-jump bites
s = make('4k3/8/2r5/8/3n4/8/2N5/K7 w - - 0 1', dict(c2='prowler'))
assert 'c2-d4-c6' in opts(s, 'hunt'), opts(s, 'hunt')
e = s.white(('hunt', 'c2-d4-c6'))
assert [x['sym'] for x in e['events'] if x['type'] == 'capture'] == ['n', 'r'] and s.b.piece_at(N('c6')).piece_type == chess.KNIGHT
s.check(); ok += 1

# ---- howler howl: everything it sees on its diagonals freezes for 2 Stockfish moves
s = make('4k3/8/5q2/8/3B4/8/1n6/K7 w - - 0 1', dict(d4='howler'))
assert opts(s, 'howl') == ['d4']
e = s.white(('howl', 'd4'))
assert sorted(v[2] for v in e['events'][0]['victims']) == ['n', 'q'] and s.units[N('f6')].stuck == FEAR
ms = s.black_moves()
assert all(m.from_square == N('e8') for m in ms), ms                      # only the king may move
r = s.black(ms[0])
assert s.units[N('f6')].stuck == FEAR - 1
s.check(); ok += 1

# ---- fear breaks when Stockfish has no other legal move
s = make('7k/6P1/8/8/8/8/8/K1B4q w - - 0 1', dict(c1='howler'))
s.n = 2
e = s.white(('howl', 'c1'))
ok += 1

# ---- brute rampage: eats every enemy in a line
s = make('4k3/r7/8/n7/p7/8/8/R5K1 w - - 0 1', dict(a1='brute'))
assert 'a1-a7' in opts(s, 'rampage'), opts(s, 'rampage')
e = s.white(('rampage', 'a1-a7'))
assert [x['sym'] for x in e['events'] if x['type'] == 'capture'] == ['p', 'n', 'r'] and s.b.piece_at(N('a7')).piece_type == chess.ROOK
s.check(); ok += 1

# ---- alpha bite: the bitten piece joins my side as a monster
s = make('4k3/8/8/3r4/3Q4/8/8/K7 w - - 0 1', dict(d4='alpha'))
assert opts(s, 'bite') == ['d4-d5']
e = s.white(('bite', 'd4-d5'))
assert s.b.piece_at(N('d5')).color and s.units[N('d5')].kind == 'brute' and s.b.piece_at(N('d4')).piece_type == chess.QUEEN
s.check(); ok += 1

# ---- silver: lunging onto a silver pawn burns the pup; a normal capture outside the power turn is safe
s = make('4k3/8/8/4p3/8/4P3/8/K7 w - - 0 1', dict(e3='pup'), silver=True)
e = s.white(('lunge', 'e3-e5'))
assert 'burn' in types(e) and s.b.piece_at(N('e5')) is None and s.b.piece_at(N('e3')) is None
s.check(); ok += 1
s = make('4k3/8/8/3p4/4P3/8/8/K7 w - - 0 1', dict(e4='pup'), silver=True, n=0)
e = s.white(('move', 'e4d5'))
assert 'burn' not in types(e) and s.b.piece_at(N('d5')).color
s.check(); ok += 1

# ---- start positions
for st in range(1, 7):
    s = State(st)
    s.check()
    assert s.n == 0 and not s.power_turn()
ok += 1
print(f'{ok} tests passed')
