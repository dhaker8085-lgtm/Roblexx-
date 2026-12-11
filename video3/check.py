"""check.py - sanity check of a video folder before the voice and the render. Prints clear errors; exit code 1 if any.
  python check.py           theme.py keys, monsters.py interface, script scenes + line ids + markers, games, leftovers
  python check.py --art     also draws every monster once (catches drawing errors)
Run it after writing theme.py, monsters.py, the script files, and after every big change."""
import ast, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'game'))

ERR, WARN = [], []
THEME_KEYS = ['TITLE', 'TOPIC', 'ARMY', 'ARMY_WORD', 'ONE', 'NAMES', 'SHORT', 'THE', 'SINGLE', 'POWER', 'RULE', 'FACT_LABEL',
              'FACT', 'POP', 'EATEN', 'TURNED', 'POWER_TURN', 'WEAKNESS', 'ACC', 'BGS', 'TELL_EYES', 'PANEL', 'GOO', 'PARTICLES',
              'SKY', 'HOST', 'INTRO', 'TEXT', 'RULESET', 'WHISPER_PROMPT', 'UPLOAD', 'END_QUESTION', 'THUMB']
KINDS = ('pup', 'prowler', 'howler', 'brute', 'alpha', 'silver')
SCENES = ['INTRO', 'RULES', 'CARDS', 'DEMOS', 'CTA', 'OUTRO'] + [f'{p}{n}' for p in ('CARD', 'POW', 'GAME', 'REP') for n in range(1, 7)]
NEED_K = dict(intro='normal eyes change pawns lunge knight hunt bishop howl2 rook rampage queen bite so but silver',
              rules='sf monster normal meter third wait five first last each king pawns newest final all',
              cta='sub', outro='which n1 n2 n3 n4 n5 sub')
EXAMPLE_WORDS = ['crater', 'crawler', 'moon worm', 'shadow walker', 'golem', 'eclipse', 'sunlight', 'sun pawn', 'lights out',
                 'werewol', 'full moon', 'prowler', 'howler', 'alpha wolf', 'silver pawn']


def err(m): ERR.append(m)
def warn(m): WARN.append(m)


# ---------------------------------------------------------------- theme.py
try:
    import theme as TH
    for k in THEME_KEYS:
        if not hasattr(TH, k): err(f'theme.py: {k} is missing (see the template theme.py for its meaning)')
    for k in ('NAMES', 'THE'):
        d = getattr(TH, k, {})
        for n in range(1, 7):
            if n not in d: err(f'theme.py: {k}[{n}] is missing')
    for k in ('SHORT', 'SINGLE', 'POWER'):
        d = getattr(TH, k, {})
        for n in range(1, 6):
            if n not in d: err(f'theme.py: {k}[{n}] is missing')
    if len(getattr(TH, 'TITLE', '')) > 100: err('theme.py: TITLE is longer than 100 characters')
except Exception as e:
    err(f'theme.py does not load: {type(e).__name__}: {e}')
    TH = None

# ---------------------------------------------------------------- monsters.py
try:
    import monsters as M
    for k in ('draw', 'sprite'):
        if not callable(getattr(M, k, None)): err(f'monsters.py: function {k}() is missing')
    for k in KINDS:
        if k not in getattr(M, 'KINDS', ()): err(f'monsters.py: KINDS has no {k!r}')
        if k not in getattr(M, 'TOPS', {}): err(f'monsters.py: TOPS has no {k!r}')
    th = getattr(M, 'THUMB', None)
    if not isinstance(th, dict) or th.get('kind') not in KINDS: warn('monsters.py: THUMB dict with a valid kind is missing (thumbnails use defaults)')
    if '--art' in sys.argv:
        import skia
        s = skia.Surface(600, 660)
        for k in KINDS:
            for act in (0., 1.):
                try: M.draw(s.getCanvas(), k, 300, 640, 500, 1.3, act)
                except Exception as e: err(f'monsters.py: draw({k!r}, act={act}) fails: {type(e).__name__}: {e}')
except Exception as e:
    err(f'monsters.py does not load: {type(e).__name__}: {e}')

# ---------------------------------------------------------------- script
MARK = re.compile(r'\{([^}]*)\}')
try:
    import script as SC
    for n in SCENES:
        if not hasattr(SC, n): err(f'script: {n} is missing (script_a.py: INTRO..CTA, script_b.py: GAME1-4/REP1-4, script_c.py: GAME5-6/REP5-6/OUTRO)')
    ids, words = {}, 0
    for sid, lead, chunks in getattr(SC, 'SCENES', []):
        ks = set()
        for ch in chunks:
            for line in ch:
                if len(line) != 3: err(f'{sid}: a line is not (id, pause, text): {line!r:.80}'); continue
                lid, gap, text = line
                if lid in ids: err(f'line id {lid!r} is used twice ({ids[lid]} and {sid})')
                ids[lid] = sid
                if text.count('{') != text.count('}'): err(f'{sid} {lid}: unbalanced {{ }} in the text')
                words += len(MARK.sub('', text).split())
                for m in MARK.findall(text):
                    if m.startswith('k:'): ks.add(m[2:])
        need = NEED_K.get(sid, '').split()
        if sid.startswith('card') and sid != 'card6': need = ['stage', 'name', 'fact']
        for k in need:
            if k not in ks: err(f'{sid}: named moment {{k:{k}}} is missing')
        if sid.startswith('game') and os.path.exists(f'game/{sid}.json'):
            steps = [int(x) for x in re.findall(r'\{s(\d+)', ' '.join(l[2] for ch in chunks for l in ch))]
            n = len(json.load(open(f'game/{sid}.json'))['log'])
            if steps != sorted(steps) or len(set(steps)) != len(steps): err(f'{sid}: step markers are not in order or repeat: {steps}')
            if steps and max(steps) >= n: err(f'{sid}: marker s{max(steps)} but the game has only {n} steps (s0..s{n - 1})')
            missing = sorted(set(range(n)) - set(steps))
            if missing: warn(f'{sid}: steps without a marker (they are shown fast): {missing[:12]}{" ..." if len(missing) > 12 else ""}')
    mins = words / 155
    print(f'script: {len(ids)} lines, {words} spoken words, about {mins:.1f} minutes of narration')
    if words and not 1400 <= words <= 2400: warn(f'script: {words} words -> about {mins:.0f} min; aim for 1,700-2,100 words (11-14 min video)')
except Exception as e:
    err(f'script does not load: {type(e).__name__}: {e}')

# ---------------------------------------------------------------- games
miss = [n for n in range(1, 7) if not os.path.exists(f'game/game{n}.json')]
if miss: warn(f'games not saved yet for stages {miss} (python game/search_all.py)')
for n in range(1, 7):
    if os.path.exists(f'game/game{n}.json'):
        g = json.load(open(f'game/game{n}.json'))
        want = n >= 5
        if bool(g.get('won')) != want: warn(f'game{n}: the saved game is a {"win" if g.get("won") else "loss"}; the story arc expects a {"win" if want else "loss"}')

# ---------------------------------------------------------------- leftovers of the example themes
if TH is not None and 'DARK SIDE OF THE MOON' not in getattr(TH, 'TITLE', '').upper():
    for f in ('theme.py', 'script_a.py', 'script_b.py', 'script_c.py'):
        if not os.path.exists(f): continue
        low = open(f, encoding='utf8').read().lower()
        for w in EXAMPLE_WORDS:
            if w in low: warn(f'{f}: contains {w!r} from an example theme - check it belongs to this theme')

for m in WARN: print('WARNING', m)
for m in ERR: print('ERROR  ', m)
print('CHECK OK' if not ERR else f'CHECK FAILED: {len(ERR)} error(s)')
sys.exit(1 if ERR else 0)
