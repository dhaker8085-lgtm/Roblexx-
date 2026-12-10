"""script.py - the whole video: scene id, pause before the scene (seconds), recordings. Do not edit per video: the texts are
in script_a.py (intro, rules, stage cards, power demos, subscribe break), script_b.py (games + reports 1-4) and
script_c.py (final battle, games 5-6, outro). Markers: see the top of render.py. Scenes whose text does not exist yet are
left out, so the picture can be tested early."""
from script_a import *
try: from script_b import *
except ImportError: pass
try: from script_c import *
except ImportError: pass

# (scene, pause before it, name of its text)
PLAN = [('intro', 0., 'INTRO'), ('rules', .5, 'RULES')]
for n_ in range(1, 6):
    PLAN += [(f'card{n_}', .5, f'CARD{n_}'), (f'pow{n_}', .5, f'POW{n_}'), (f'game{n_}', .4, f'GAME{n_}'), (f'rep{n_}', 1.0, f'REP{n_}')]
    if n_ == 3: PLAN.append(('cta', .4, 'CTA'))
PLAN += [('card6', .5, 'CARD6'), ('pow6', .5, 'POW6'), ('game6', .6, 'GAME6'), ('rep6', 2.4, 'REP6'), ('outro', .5, 'OUTRO')]
if 'OUTRO' not in globals():
    OUTRO = [[("o1", .4, "So, {k:which}which monster was the best? {k:n1}One, {k:n2}two, {k:n3}three, {k:n4}four, or {k:n5}five? "
                         "Tell me in the comments. And {k:sub}subscribe.")]]
SCENES = [(s_, d_, globals()[v_]) for s_, d_, v_ in PLAN if v_ in globals()]

# scenes that start with the goo wipe
WIPES = [s_ for s_, _, _ in SCENES if s_ != 'intro' and not s_.startswith('rep')]
