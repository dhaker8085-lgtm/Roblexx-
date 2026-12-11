"""game/rules.py - the full rules of the monster chess variant (the same for every theme; names come from theme.py).
Internal kind names: pup (pawn), prowler (knight), howler (bishop), brute (rook), alpha (queen), silver (Stockfish's pawns in the
final battle = the theme's WEAKNESS). Stockfish only ever sees a normal chess position (no power turn, no frozen pieces).

Base rule: normal chess legality always applies (checks, pins, legal king moves). Kings are immune to every power.

POWER TURN      My pieces look like normal pieces. Every 3rd move of mine (3, 6, 9 ...) is a POWER TURN (from stage 5:
                every 2nd move): on that move ONE of my monsters can use its power (or I can just make a normal move).
PUP (pawn)      JUMP ('lunge'): eats an enemy 1 or 2 squares away, leaping over anything in between. Any direction
                (theme.RULESET jump_any_direction=True, never onto my first row) or only straight/diagonally ahead (False).
                On the last row it becomes a queen.
PROWLER (knight) CHAIN ('hunt'): it captures with a knight jump, and if another enemy is a knight jump away from where it
                landed, it bites that one too, and again (up to 3 bites in one turn).
HOWLER (bishop) FREEZE ('howl'): instead of moving, every enemy it can see on its 4 diagonals can't move on Stockfish's
                next 2 moves (if every legal move of Stockfish is frozen, the freeze breaks).
BRUTE (rook)    LINE ('rampage'): it charges along a line and eats EVERY enemy in its path (at least two), stopping on the
                last one it ate. Own pieces stop it.
ALPHA (queen)   TURN ('bite'): instead of moving, it bites an enemy next to it. It turns into one of my monsters of the
                same kind (a pawn becomes a pup, and so on).
SILVER (final)  Stockfish's pawns carry the weakness. A monster that eats one with its power (jump, chain, line) or bites one
                burns. Outside the power turn my pieces are normal, so normal captures of them are safe.

Frozen enemy pieces count down after each Stockfish move.
"""
import os, sys
import chess

sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the video folder (theme.py)
try:
    import theme as _TH
    RULESET = dict(getattr(_TH, 'RULESET', {}))
except ImportError:
    RULESET = {}
ANY_DIRECTION = RULESET.get('jump_any_direction', True)

CYCLE, FEAR = 3, 2
FAST = {5: 2, 6: 2}      # stage -> power-turn cycle: from stage 5 the power turn comes every other move
KIND = {chess.PAWN: 'pup', chess.KNIGHT: 'prowler', chess.BISHOP: 'howler', chess.ROOK: 'brute', chess.QUEEN: 'alpha'}
MONSTERS = ('pup', 'prowler', 'howler', 'brute', 'alpha')
VALUE = dict(pup=1, prowler=3, howler=3.3, brute=5, alpha=9)
TOP = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/'
SETUPS = {  # start position, which kinds of white pieces are monsters, do Stockfish's pawns carry the weakness
    1: (TOP + '4K3 w kq - 0 1', ('pup',), False),
    2: (TOP + '1N2K1N1 w kq - 0 1', ('prowler',), False),
    3: (TOP + '2B1KB2 w kq - 0 1', ('howler',), False),
    4: (TOP + 'R3K2R w KQkq - 0 1', ('brute',), False),
    5: (os.environ.get('FEN5', TOP + '3QK3 w kq - 0 1'), ('alpha',), False),
    6: (TOP + 'RNBQKBNR w KQkq - 0 1', MONSTERS, True),
}
DIAG = [(1, 1), (-1, 1), (1, -1), (-1, -1)]
ORTH = [(0, 1), (0, -1), (1, 0), (-1, 0)]
BUDGET = {chess.PAWN: 8, chess.KNIGHT: 2, chess.BISHOP: 2, chess.ROOK: 2, chess.QUEEN: 1}


def neighbours(sq): return list(chess.SquareSet(chess.BB_KING_ATTACKS[sq]))
def jumps(sq): return list(chess.SquareSet(chess.BB_KNIGHT_ATTACKS[sq]))


def step(sq, d, k=1):
    a, b = chess.square_file(sq) + d[0] * k, chess.square_rank(sq) + d[1] * k
    return chess.square(a, b) if 0 <= a < 8 and 0 <= b < 8 else None


class Unit:
    __slots__ = ('id', 'kind', 'stuck')

    def __init__(self, id, kind=None):
        self.id, self.kind, self.stuck = id, kind, 0

    def copy(self):
        u = Unit(self.id, self.kind)
        u.stuck = self.stuck
        return u


class State:
    def __init__(self, stage=None):
        self.units, self.next_id, self.silver, self.n = {}, 0, False, 0       # n = my moves made so far
        self.cycle = FAST.get(stage, CYCLE)
        if stage:
            fen, kinds, silver = SETUPS[stage]
            self.b = chess.Board(fen)
            self.silver = silver
            for i, (sq, p) in enumerate(sorted(self.b.piece_map().items())):
                if p.color: k = KIND.get(p.piece_type)
                else: k = 'silver' if silver and p.piece_type == chess.PAWN else None
                self.units[sq] = Unit(i, k if (k in kinds or k == 'silver') else None)
            self.next_id = len(self.units)

    def copy(self):
        s = State()
        s.b = self.b.copy(stack=False)
        s.units = {k: u.copy() for k, u in self.units.items()}
        s.next_id, s.silver, s.n, s.cycle = self.next_id, self.silver, self.n, self.cycle
        return s

    def power_turn(self, k=None):
        """is my move number k (1-based; default: the next one) a power turn?"""
        k = self.n + 1 if k is None else k
        return k % self.cycle == 0

    # -------------------------------------------------- helpers
    def _kill(self, sq):
        return self.units.pop(sq), self.b.remove_piece_at(sq)

    def _enemy(self, sq):
        p = self.b.piece_at(sq)
        return p is not None and not p.color and p.piece_type != chess.KING

    def _mine(self, sq):
        p = self.b.piece_at(sq)
        return p is not None and p.color

    def _settle(self):
        self.b.castling_rights = self.b.clean_castling_rights()
        if self.b.ep_square is not None and self.b.status() & chess.STATUS_INVALID_EP_SQUARE: self.b.ep_square = None
        self.b.clear_stack()

    def _hop(self, u, a, b, ev, how):
        """move my unit from a to b outside normal chess, eating what stands on b"""
        if self.b.piece_at(b) is not None:
            cu, p = self._kill(b)
            ev.append(dict(type='capture', id=cu.id, by=u.id, sq=b, sym=p.symbol(), hop=how))
        ev.append(dict(type='move', id=u.id, frm=a, to=b, hop=how))
        self.b.set_piece_at(b, self.b.remove_piece_at(a))
        self.units[b] = self.units.pop(a)

    def _do_move(self, m, ev):
        """plain chess move + bookkeeping; returns (moved unit, captured unit, is castling)"""
        b = self.b
        mover, colour, castle, cap_sq = self.units[m.from_square], b.turn, b.is_castling(m), None
        if b.is_en_passant(m): cap_sq = m.to_square + (-8 if colour else 8)
        elif b.piece_at(m.to_square): cap_sq = m.to_square
        cu = self.units.get(cap_sq) if cap_sq is not None else None
        ev.append(dict(type='move', id=mover.id, frm=m.from_square, to=m.to_square))
        if cu: ev.append(dict(type='capture', id=cu.id, by=mover.id, sq=cap_sq, sym=b.piece_at(cap_sq).symbol()))
        b.push(m)
        if cu: self.units.pop(cap_sq)
        self.units[m.to_square] = self.units.pop(m.from_square)
        if castle:
            r = 0 if colour else 56
            f, t = (r + 7, r + 5) if chess.square_file(m.to_square) == 6 else (r, r + 3)
            ru = self.units[t] = self.units.pop(f)
            ev.append(dict(type='move', id=ru.id, frm=f, to=t))
        if m.promotion:
            mover.kind = None                                    # a promoted pup is a normal queen
            sym = chess.piece_symbol(m.promotion)
            ev.append(dict(type='promote', id=mover.id, sym=sym.upper() if colour else sym))
        return mover, cu, castle

    def _count(self, colour, pt):
        return len(self.b.pieces(pt, colour))

    # -------------------------------------------------- my powers (power turn only)
    def _lunges(self, sq):
        """1 or 2 squares over anything: in ANY of the 8 directions (never onto my first row), or only ahead"""
        out = []
        for d in (DIAG + ORTH if ANY_DIRECTION else ((0, 1), (1, 1), (-1, 1))):
            for k in (1, 2):
                t = step(sq, d, k)
                if t is None: break
                if self._enemy(t) and chess.square_rank(t) != 0:
                    out.append(t)
        # the normal pawn captures are not a power
        return [t for t in out if t not in chess.SquareSet(chess.BB_PAWN_ATTACKS[chess.WHITE][sq])]

    def _hunts(self, sq):
        """chains of 2 or 3 knight-jump bites starting from sq (one bite is just a normal knight capture)"""
        out = []
        for a in jumps(sq):
            if not self._enemy(a): continue
            for b in jumps(a):
                if b == a or not self._enemy(b): continue
                out.append([sq, a, b])
                for c in jumps(b):
                    if c in (a, b) or not self._enemy(c): continue
                    out.append([sq, a, b, c])
        return out

    def _seen(self, sq, dirs):
        """enemies visible along dirs: the first piece in each direction, if it is an enemy"""
        out = []
        for d in dirs:
            k = 1
            while True:
                s = step(sq, d, k)
                if s is None: break
                if self.b.piece_at(s) is not None:
                    if self._enemy(s): out.append(s)
                    break
                k += 1
        return out

    def _howl(self, sq):
        return [t for t in self._seen(sq, DIAG) if self.units[t].stuck == 0]

    def _rampages(self, sq):
        out = []
        for d in ORTH:
            k, eaten = 1, []
            while True:
                s = step(sq, d, k)
                if s is None: break
                p = self.b.piece_at(s)
                if p is not None:
                    if p.color or p.piece_type == chess.KING: break
                    eaten.append(s)
                    if len(eaten) >= 2: out.append((s, list(eaten)))
                k += 1
        return out

    def _bites(self, sq):
        out = []
        for t in neighbours(sq):
            if not self._enemy(t): continue
            p = self.b.piece_at(t)
            if p.piece_type == chess.PAWN and chess.square_rank(t) in (0, 7): continue
            if self._count(chess.WHITE, p.piece_type) >= BUDGET[p.piece_type]: continue
            out.append(t)
        return out

    def options(self):
        out = []
        for m in self.b.legal_moves:
            if m.promotion not in (None, chess.QUEEN): continue
            out.append(('move', m.uci()))
        if not self.power_turn(): return out
        q = chess.square_name
        for sq, u in self.units.items():
            if not self.b.color_at(sq): continue
            if u.kind == 'pup':
                for t in self._lunges(sq):
                    if chess.square_rank(t) == 7 and self._count(chess.WHITE, chess.QUEEN) >= 1: continue
                    out.append(('lunge', q(sq) + '-' + q(t)))
            elif u.kind == 'prowler':
                for p in self._hunts(sq): out.append(('hunt', '-'.join(q(z) for z in p)))
            elif u.kind == 'howler':
                if len(self._howl(sq)) >= 1: out.append(('howl', q(sq)))
            elif u.kind == 'brute':
                for z, eaten in self._rampages(sq): out.append(('rampage', q(sq) + '-' + q(z)))
            elif u.kind == 'alpha':
                for t in self._bites(sq): out.append(('bite', q(sq) + '-' + q(t)))
        return out

    def _burn(self, u, sq, ev):
        """a monster that ate the weakness burns"""
        self._kill(sq)
        ev.append(dict(type='burn', id=u.id, sq=sq))

    def white(self, opt):
        """apply my action in place. Returns the event dict, or None if it would leave my king in check."""
        ev = []
        kind, arg = opt
        san = None
        P = chess.parse_square
        sq = [P(x) for x in arg.split('-')] if kind != 'move' else None
        pt = self.power_turn()
        silver_eaten = False
        if kind == 'move':
            m = chess.Move.from_uci(arg)
            san = self.b.san(m)
            mover, _, _ = self._do_move(m, ev)
        elif kind == 'lunge':
            a, t = sq
            mover = self.units[a]
            silver_eaten = self.units[t].kind == 'silver'
            self._hop(mover, a, t, ev, 'lunge')
            ev.append(dict(type='lunge', id=mover.id, frm=a, to=t))
            if chess.square_rank(t) == 7:
                self.b.set_piece_at(t, chess.Piece(chess.QUEEN, chess.WHITE))
                mover.kind = None
                ev.append(dict(type='promote', id=mover.id, sym='Q'))
            self.b.turn, self.b.ep_square = chess.BLACK, None
        elif kind == 'hunt':
            mover = self.units[sq[0]]
            for a, z in zip(sq, sq[1:]):
                silver_eaten |= self.units[z].kind == 'silver'
                self._hop(mover, a, z, ev, 'hunt')
            ev.append(dict(type='hunt', id=mover.id, path=list(sq), bites=len(sq) - 1))
            self.b.turn, self.b.ep_square = chess.BLACK, None
        elif kind == 'howl':
            a = sq[0]
            mover = self.units[a]
            hit = self._howl(a)
            for t in hit: self.units[t].stuck = FEAR
            ev.append(dict(type='howl', id=mover.id, sq=a, victims=[(t, self.units[t].id, self.b.piece_at(t).symbol()) for t in hit]))
            self.b.turn, self.b.ep_square = chess.BLACK, None
        elif kind == 'rampage':
            a, z = sq
            mover = self.units[a]
            eaten = next(e for zz, e in self._rampages(a) if zz == z)
            cur = a
            for t in eaten:
                silver_eaten |= self.units[t].kind == 'silver'
                self._hop(mover, cur, t, ev, 'rampage')
                cur = t
            ev.append(dict(type='rampage', id=mover.id, path=[a] + eaten))
            self.b.turn, self.b.ep_square = chess.BLACK, None
        else:  # bite
            a, t = sq
            mover = self.units[a]
            vu = self.units[t]
            silver_eaten = vu.kind == 'silver'
            p = self.b.piece_at(t)
            if silver_eaten:
                cu, _ = self._kill(t)
                ev.append(dict(type='capture', id=cu.id, by=mover.id, sq=t, sym=p.symbol(), hop='bite'))
                ev.append(dict(type='bite', id=mover.id, sq=a, to=t, vid=vu.id, sym=p.symbol(), turned=False))
            else:
                self.b.set_piece_at(t, chess.Piece(p.piece_type, chess.WHITE))
                vu.kind, vu.stuck = KIND[p.piece_type], 0
                ev.append(dict(type='bite', id=mover.id, sq=a, to=t, vid=vu.id, sym=p.symbol(), turned=True))
            self.b.turn, self.b.ep_square = chess.BLACK, None
        if self.silver and silver_eaten and kind != 'move':
            usq = next(s for s, u in self.units.items() if u is mover) if kind != 'bite' else sq[0]
            self._burn(mover, usq, ev)
        self.n += 1
        ev.append(dict(type='turn', n=self.n, full=pt, next_full=self.power_turn()))
        self._settle()
        if self.b.is_attacked_by(chess.BLACK, self.b.king(chess.WHITE)): return None
        # a bitten piece may give check: Stockfish must be able to answer it, and the position must stay valid
        if self.b.status() != chess.STATUS_VALID: return None
        return dict(side='w', kind=kind, arg=arg, san=san, events=ev, fen=self.b.fen(), status=self.status(), pt=pt)

    # -------------------------------------------------- Stockfish's turn
    def black_moves(self):
        ms = list(self.b.legal_moves)
        free = [m for m in ms if self.units[m.from_square].stuck == 0]
        return free if free else ms

    def result_after_white(self): return 'win' if self.b.is_checkmate() else None

    def black(self, m):
        ev = []
        san = self.b.san(m)
        frozen = [u for u in self.units.values() if u.stuck]
        broke = self.units[m.from_square].stuck > 0
        self._do_move(m, ev)
        for u in frozen: u.stuck -= 1
        if broke: ev.append(dict(type='brave', sq=m.to_square))
        self._settle()
        if self.b.was_into_check(): return None
        return dict(side='b', kind='move', arg=m.uci(), san=san, events=ev, fen=self.b.fen(), status=self.status())

    def lost(self):
        """my king is in check and neither a move nor a power can save it"""
        return self.b.is_check() and not any(self.copy().white(o) for o in self.options())

    def status(self):
        q = chess.square_name
        return dict(n=self.n, next_full=self.power_turn(),
                    stuck={u.id: u.stuck for u in self.units.values() if u.stuck},
                    pieces={q(s): (u.id, u.kind) for s, u in sorted(self.units.items())})

    def check(self):
        assert set(self.units) == set(self.b.piece_map()), 'units and board differ'
        ids = [u.id for u in self.units.values()]
        assert len(set(ids)) == len(ids) and max(ids) < self.next_id, 'duplicate ids'
        for s, u in self.units.items():
            p = self.b.piece_at(s)
            if u.kind == 'silver': assert not p.color and p.piece_type == chess.PAWN, 'silver that is not a black pawn'
            else: assert not u.kind or p.color, 'a monster on the wrong side'
            assert not u.stuck or not p.color, 'a frozen white piece'
            assert u.kind in (None, 'silver') or KIND[p.piece_type] == u.kind, 'kind and piece differ'
