"""game/search_all.py - finds all 6 games of the video, unattended.
  python game/search_all.py [MINUTES_PER_STAGE] [--redo] [--stages 1,2,3]
Default 10 minutes per stage (about 1 hour in all with 22 workers). The story arc is fixed: I LOSE stages 1-4 (stage 4's
monster can not beat Stockfish anyway) and WIN stages 5-6. For every stage it searches in rounds (game/find.py, max 5
minutes each, run as a child process with a time limit so a hung Stockfish can never block the night), then replays the
best games with real Stockfish (game/pick.py) and saves the first one that repeats exactly as game/gameN.json.
Resumable: the seconds already searched are stored in game/bestN{w|l}.json, and stages whose gameN.json exists are skipped
(use --redo to search them again). If a stage found no game with the right ending, it keeps searching up to 3x the time.
Needs Stockfish: see game/find.py (STOCKFISH env variable or a 'stockfish' folder next to the video folder)."""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import find, pick

ARC = {1: 'l', 2: 'l', 3: 'l', 4: 'l', 5: 'w', 6: 'w'}


def best(stage, end):
    p = os.path.join(HERE, f'best{stage}{end}.json')
    return json.load(open(p)) if os.path.exists(p) else dict(tried=0, secs=0, games=[])


def run_stage(stage, secs):
    end = ARC[stage]
    limit = secs
    while True:
        b = best(stage, end)
        left = limit - b.get('secs', 0)
        if left <= 0:
            if b['games'] or limit >= 3 * secs: break
            limit += secs                     # nothing with the right ending yet: search longer
            print(f'stage {stage}: no {"win" if end == "w" else "loss"} found yet, searching {secs} s more', flush=True)
            continue
        part = min(left, 300)
        try:
            subprocess.run([sys.executable, os.path.join(HERE, 'find.py'), str(stage), str(part), '0', end],
                           timeout=part + 180, check=False)
        except subprocess.TimeoutExpired:
            print(f'stage {stage}: round hung and was stopped (finished rounds are kept)', flush=True)
            b = best(stage, end)               # count the lost round so a hung engine can not loop forever
            b['secs'] = b.get('secs', 0) + part
            json.dump(b, open(os.path.join(HERE, f'best{stage}{end}.json'), 'w'))
    b = best(stage, end)
    for g in b['games'][:12]:                  # best score first; take the first one Stockfish repeats exactly
        if pick.verify(stage, end, g['seed'], write=True, quiet=True):
            print(f"stage {stage}: saved game{stage}.json  ({'WIN' if g['won'] else 'LOSS'}, {g['moves']} moves, "
                  f"score {g['score']}, {b['tried']} games tried in {b.get('secs', 0)} s)", flush=True)
            return True
    print(f'stage {stage}: NO usable game - run again with more minutes', flush=True)
    return False


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    minutes = float(args[0]) if args else 10
    stages = [1, 2, 3, 4, 5, 6]
    if '--stages' in sys.argv: stages = [int(x) for x in sys.argv[sys.argv.index('--stages') + 1].split(',')]
    redo = '--redo' in sys.argv
    find.SF = find.find_stockfish()
    os.environ['STOCKFISH'] = find.SF          # child processes use the same engine
    print('Stockfish:', find.SF, flush=True)
    t0, ok = time.time(), {}
    for st in stages:
        if not redo and os.path.exists(os.path.join(HERE, f'game{st}.json')):
            print(f'stage {st}: game{st}.json exists, skipped (--redo to search again)', flush=True)
            ok[st] = True
            continue
        if redo:
            for e in 'wl':
                p = os.path.join(HERE, f'best{st}{e}.json')
                if os.path.exists(p): os.replace(p, p + '.old')
        ok[st] = run_stage(st, int(minutes * 60))
    find.close()
    print(f'done in {(time.time() - t0) / 60:.0f} min:', ', '.join(f'stage {k} {"OK" if v else "MISSING"}' for k, v in ok.items()))
    print('next: python game/pick.py N  (numbered steps of each game, to write script_b/script_c)')
    sys.exit(0 if all(ok.values()) else 1)
