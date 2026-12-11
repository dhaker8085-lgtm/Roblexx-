"""make_upload.py - the upload pack, from theme.UPLOAD, the final timeline and the real game files:
  python make_upload.py
-> deliver/SEO_PACK.txt     titles, description (with chapters and real game stats), tags, settings, pinned comment, checklist
   deliver/captions_en.srt  English subtitles from the word times
   deliver/upload.json      {title, description, tags, category, video, thumbnail, captions, made_for_kids, language}
                            (paths relative to deliver/)
Stops if a text is longer than YouTube allows or a chapter is shorter than 10 seconds. No links, no personal data.
The channel name is optional: WORKSPACE/studio.json {"channel_name": "..."} (used only in the subscribe line)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'game'))
import render as R
import theme as TH
from finish import final_name

U = TH.UPLOAD
OUT = 'deliver/'
os.makedirs(OUT, exist_ok=True)
T = json.load(open('voice/timeline.json', encoding='utf8'))
G = {n: json.load(open(f'game/game{n}.json')) for n in range(1, 7)}
tried = {n: G[n].get('tried', 0) for n in G}
total = sum(tried.values())
try:
    import find
    nodes = f'{find.NODES:,} nodes per move'
except Exception: nodes = 'a fixed search per move'
studio = os.path.join(os.path.dirname(HERE), 'studio.json')
CHANNEL = (json.load(open(studio, encoding='utf8')).get('channel_name') or '').strip() if os.path.exists(studio) else ''


def ts(t): return f'{int(t // 60)}:{int(t % 60):02d}'


ch = U['chapters']
starts = [(0, ch['intro']), (R.cut_time('rules'), ch['rules'])]
starts += [(R.cut_time(f'card{n}'), f'Stage {n}: {ch[n]}') for n in range(1, 6)]
starts += [(R.cut_time('card6'), ch[6]), (R.cut_time('outro'), ch['outro'])]
ends = [t for t, _ in starts[1:]] + [T['total']]
assert all(int(b) - int(a) >= 10 for (a, _), b in zip(starts, ends)), 'a chapter is shorter than 10 seconds'
CHAPTERS = '\n'.join(f'{ts(t)} {name}' for t, name in starts)
RESULTS = '\n'.join(f"Stage {n} ({TH.SHORT[n].title() if n < 6 else 'final battle'}): {'WON' if G[n]['won'] else 'lost'} in {G[n]['moves']} moves"
                    for n in range(1, 7))

TITLES = U['titles']
LINES = '\n'.join(f'{e} {name}: {d}' for e, name, d in (U['lines'][n] for n in range(1, 7)))
SUB = f'Subscribe to {CHANNEL} for more weird chess armies!' if CHANNEL else 'Subscribe for more weird chess armies!'
DESC = f"""{U['hook']}

{U['story']}

{U['stakes']}

{U['army_head']}
{LINES}

\U0001F4AC {U['question']}

\U0001F514 {SUB}

⏱️ CHAPTERS
{CHAPTERS}

⚙️ HOW IT WORKS
This is a modded chess show. Every Stockfish move is a real Stockfish move ({nodes}, choosing from its normal legal moves). Stockfish doesn't know about the monsters or their powers. My moves were picked for a fun game, and the six games were chosen from {total:,} computer-played attempts.

{U['hashtags']}"""

TAGS = list(dict.fromkeys(U['tags']))
PINNED = f"Be honest: {U['question'][0].lower() + U['question'][1:]} {U.get('emoji', '')}\n" + \
         '\n'.join(f'{e} {name}' for e, name, _ in (U['lines'][n] for n in range(1, 6)))

size = lambda t: len(t.encode('utf-16-le')) // 2
tag_size = lambda ts_: sum(len(t) + (2 if ' ' in t else 0) for t in ts_) + len(ts_) - 1
checks = [(f'title {i + 1}', size(t), 100) for i, t in enumerate(TITLES)] + [('description', size(DESC), 5000), ('tags', tag_size(TAGS), 500)]
for name, n, lim in checks:
    print(f'{name}: {n} of {lim}')
    assert n <= lim, name + ' is too long'
for t in TITLES + [DESC]: assert '<' not in t and '>' not in t, 'YouTube does not allow < or >'
assert 'http' not in DESC and 'www.' not in DESC, 'no links in the description'
assert 1 <= DESC.count('#') <= 5

BAR = '=' * 72
txt = f"""{BAR}
SEO PACK - {TH.TITLE}
{BAR}

--- TITLE (use this one) ---
{TITLES[0]}

--- OTHER TITLES (for A/B tests) ---
""" + '\n'.join(TITLES[1:]) + f"""

--- THUMBNAIL ---
thumbnail_1.jpg (1280x720, upload this), thumbnail_1.png (1920x1080). AI prompts in the same style: thumbnail_prompts.txt

--- DESCRIPTION ---
{DESC}

--- TAGS ---
{', '.join(TAGS)}

--- SETTINGS ---
Video file        : {final_name()}
Subtitles         : captions_en.srt (English)
Category          : Gaming
Video language    : English
Made for kids     : answer this yourself when you publish (suggested: No)
Altered / AI      : No (a cartoon that does not look real)
Comments          : On

--- END SCREEN ---
A subscribe button and one more video, from {ts(R.K('outro', 'sub') + 2)} to the end.

--- PINNED COMMENT ---
{PINNED}

--- THE GAMES (real Stockfish moves) ---
{RESULTS}
Games tried per stage: {', '.join(f'{v:,}' for v in tried.values())} (total {total:,})

--- BEFORE YOU PUBLISH ---
[ ] watched the whole video once with sound
[ ] the voice you used allows commercial use (Edge voices / your ElevenLabs plan)
[ ] answered the audience and AI questions
[ ] added the end screen, pinned the comment
"""
open(OUT + 'SEO_PACK.txt', 'w', encoding='utf-8-sig').write(txt)

# ---------------------------------------------------------------- subtitles from the word times
W = T['words']
cues, cur = [], []


def flush():
    if cur: cues.append(list(cur)); cur.clear()


for i, (a, b, w, line) in enumerate(W):
    if cur:
        n = len(' '.join(x[2] for x in cur))
        if (line != cur[-1][3] or a - cur[-1][1] > .7 or n + 1 + len(w) > 74 or a - cur[0][0] > 5.5
                or (cur[-1][2][-1] in '.!?' and n > 14) or (cur[-1][2][-1] in ',:' and n > 48)): flush()
    cur.append((a, b, w, line))
flush()
text = lambda c: ' '.join(x[2] for x in c)
i = 0
while i < len(cues):                     # a caption that is too quick to read joins a neighbour
    nxt = cues[i + 1][0][0] if i + 1 < len(cues) else T['total']
    if len(text(cues[i])) / max(.05, nxt - .04 - cues[i][0][0]) > 22:
        near = [k for k in (i - 1, i) if 0 <= k < len(cues) - 1 and len(text(cues[k]) + ' ' + text(cues[k + 1])) <= 80
                and cues[k + 1][0][0] - cues[k][-1][1] < .7 and cues[k + 1][-1][1] - cues[k][0][0] < 6]
        if near:
            k = min(near, key=lambda k: cues[k + 1][0][0] - cues[k][-1][1])
            cues[k:k + 2] = [cues[k] + cues[k + 1]]
            continue
    i += 1


def stamp(t):
    ms = round(t * 1000)
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def wrap(t):
    if len(t) <= 40: return t
    cut = min((i for i, ch in enumerate(t) if ch == ' '), key=lambda i: abs(i - len(t) / 2) - (4 if t[i - 1] in ',.!?' else 0))
    return t[:cut] + '\n' + t[cut + 1:]


out, last = [], 0
for i, c in enumerate(cues):
    a, b = c[0][0], c[-1][1] + .3
    b = max(b, a + 1.0, a + len(text(c)) / 18)
    if i + 1 < len(cues): b = min(b, cues[i + 1][0][0] - .04)
    assert a >= last and b > a, (i, a, b)
    last = b
    out.append(f'{i + 1}\n{stamp(a)} --> {stamp(b)}\n' + wrap(text(c)) + '\n')
open(OUT + 'captions_en.srt', 'w', encoding='utf-8').write('\n'.join(out))
assert [x[2] for c in cues for x in c] == [x[2] for x in W]

json.dump(dict(title=TITLES[0], description=DESC, tags=TAGS, category=20, video=final_name(), thumbnail='thumbnail_1.jpg',
               captions='captions_en.srt', made_for_kids=False, language='en'),
          open(OUT + 'upload.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
missing = [f for f in (final_name(), 'thumbnail_1.jpg') if not os.path.exists(OUT + f)]
print(f'subtitles: {len(cues)} captions | deliver/SEO_PACK.txt, captions_en.srt, upload.json written'
      + (f' | not made yet: {", ".join(missing)} (finish.py / make_thumbs.py)' if missing else ''))
print(CHAPTERS)
