"""voice.py - records the script with tts.py (free Edge voice or your own ElevenLabs voice, see .env), finds the time of
every word offline (faster-whisper, model medium.en, downloaded automatically the first time) and builds the video timeline.

Script format (script.py):  SCENES = [(scene_id, lead_seconds, [chunk, chunk, ...]), ...]
  chunk = list of (line_id, gap_before, "Spoken text with {markers} in front of the word they belong to")
One chunk is one recording, so keep it to a few sentences.

  python voice.py record     only records chunks that are new or changed, then aligns them, then builds the timeline
  python voice.py timeline   rebuilds voice/timeline.json and voice/voice_full.wav from the recordings
Recordings are cached in voice/rec/<hash of voice + text>.mp3 (+ .json word times): changing one line re-records only
its chunk, changing the voice re-records everything. Lines whose words were badly heard are marked '<-- CHECK'.
"""
import os, re, sys, json, hashlib, subprocess, wave, difflib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
import tts
import theme as TH

SR = 48000
NUM = dict(zip('0 1 2 3 4 5 6 7 8 9 10 13 16 19 20'.split(), 'zero one two three four five six seven eight nine ten thirteen sixteen nineteen twenty'.split()))
MARK = re.compile(r'\{([^}]*)\}')
TAIL = 14.0


def norm(w):
    """a spoken word -> list of comparable tokens ('D6.' -> ['d', 'six'])"""
    w = w.lower().replace("'", '').replace('’', '')
    out = []
    for t in re.findall(r'[a-z]+|\d+', w): out.append(NUM.get(t, t))
    return out


def parse(text):
    """-> clean text, list of words, {word index: [markers]}; a marker belongs to the next word"""
    words, marks = [], {}
    for part in re.split(r'(\{[^}]*\})', text):
        m = MARK.fullmatch(part)
        if m: marks.setdefault(len(words), []).append(m.group(1))
        else: words += part.split()
    return ' '.join(words), words, marks


def chunk_file(text): return f"voice/rec/{hashlib.sha1(f'{tts.voice_tag()}|{text}'.encode()).hexdigest()[:14]}"


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def chunks(scenes):
    for sid, lead, chs in scenes:
        for ch in chs: yield ch, ' '.join(parse(l[2])[0] for l in ch)


def record(scenes):
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs('voice/rec', exist_ok=True)
    todo = {t: chunk_file(t) for _, t in chunks(scenes) if not os.path.exists(chunk_file(t) + '.mp3')}
    print(f'{len(todo)} chunks to record, {sum(map(len, todo))} characters')

    def one(kv):
        t, f = kv
        err = ''
        for k in range(3):
            try:
                tts.say(t, f + '.tmp.mp3')
                os.replace(f + '.tmp.mp3', f + '.mp3')
                return t, None
            except SystemExit as e: err = str(e)[:200]
        return t, 'FAILED ' + err
    bad = 0
    with ThreadPoolExecutor(4) as ex:
        for t, r in ex.map(one, todo.items()):
            if r:
                bad += 1
                print('  ', r, '|', t[:60])
    print('recorded', len(todo) - bad, 'failed', bad)
    return bad == 0


def align(scenes):
    os.environ['HF_HUB_OFFLINE'] = '1'
    todo = [(t, chunk_file(t)) for _, t in chunks(scenes) if not os.path.exists(chunk_file(t) + '.json')]
    if not todo: return
    from faster_whisper import WhisperModel
    try: m = WhisperModel('medium.en', device='cuda', compute_type='float16')       # the GPU is much faster when the CPU is busy
    except Exception: m = WhisperModel('medium.en', device='cpu', compute_type='int8', cpu_threads=10)
    for text, f in todo:
        x = load(f + '.mp3')
        segs, _ = m.transcribe(f + '.mp3', word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                               initial_prompt=TH.WHISPER_PROMPT)
        hyp = []
        for s in segs:
            for w in s.words:
                tk = norm(w.word)
                for j, tok in enumerate(tk):
                    d = (w.end - w.start) / len(tk)
                    hyp.append((tok, w.start + j * d, w.start + (j + 1) * d))
        words = text.split()
        ref = [(tok, i) for i, w in enumerate(words) for tok in norm(w)]
        st, en = [None] * len(words), [None] * len(words)
        hit = 0
        for b in difflib.SequenceMatcher(None, [r[0] for r in ref], [h[0] for h in hyp], autojunk=False).get_matching_blocks():
            for k in range(b.size):
                i = ref[b.a + k][1]
                h = hyp[b.b + k]
                st[i] = h[1] if st[i] is None else min(st[i], h[1])
                en[i] = h[2] if en[i] is None else max(en[i], h[2])
                hit += 1
        # fill words the recogniser spelled differently from their neighbours
        dur = len(x) / SR
        i = 0
        while i < len(words):
            if st[i] is not None:
                i += 1
                continue
            j = i
            while j < len(words) and st[j] is None: j += 1
            a = en[i - 1] if i else 0.
            z = st[j] if j < len(words) else dur
            for k in range(i, j):
                st[k] = a + (z - a) * (k - i) / (j - i)
                en[k] = a + (z - a) * (k - i + 1) / (j - i)
            i = j
        json.dump(dict(words=list(zip(words, [round(v, 3) for v in st], [round(v, 3) for v in en])), matched=hit, total=len(ref), dur=dur,
                       heard=' '.join(h[0] for h in hyp)), open(f + '.json', 'w'))
        print(f'{hit}/{len(ref)} tokens matched, {dur:.1f}s | {text[:70]}', '' if hit >= len(ref) * .9 else '   <-- CHECK: ' + ' '.join(h[0] for h in hyp)[:160])


def timeline(scenes, write=True):
    t = 0.
    rows, marks, words_out, scene_t, parts = [], [], [], [], []
    for sid, lead, chs in scenes:
        t += lead
        s0 = t
        firstrow = len(rows)
        for ch in chs:
            text = ' '.join(parse(l[2])[0] for l in ch)
            f = chunk_file(text)
            A = json.load(open(f + '.json'))['words']
            x = load(f + '.mp3')
            k = 0
            bounds = []
            for lid, gap, raw in ch:
                _, ws, mk = parse(raw)
                bounds.append((lid, gap, mk, k, k + len(ws)))
                k += len(ws)

            def quiet(a, b):
                """quietest moment between two times"""
                if b - a < .03: return (a + b) / 2
                best = (9, a)
                for q in np.arange(a, b, .01):
                    i = int(q * SR)
                    best = min(best, (float(np.abs(x[max(0, i - 480):i + 480]).mean()), q))
                return best[1]
            for n, (lid, gap, mk, a, b) in enumerate(bounds):
                lo = max(0., A[a][1] - .07) if n == 0 else prev_cut
                if n and lo < A[a][1] - .12: lo = A[a][1] - .12
                if n + 1 < len(bounds):
                    cut = quiet(max(A[b - 1][1] + .05, A[b - 1][2] - .06), max(A[b - 1][2] - .04, A[b][1]) + .02)
                    hi = min(cut, A[b - 1][2] + .3)
                    prev_cut = cut
                else: hi = min(len(x) / SR, A[b - 1][2] + .35)
                t += gap
                rows.append(dict(id=lid, scene=sid, t=round(t, 3), end=round(t + hi - lo, 3)))
                parts.append((t, f, lo, hi))
                for i in range(a, b):
                    words_out.append((round(t + A[i][1] - lo, 3), round(t + A[i][2] - lo, 3), A[i][0], lid))
                for i, ms in mk.items():
                    q = t + (A[a + i][1] - lo if a + i < b else hi - lo)
                    for m in ms: marks.append(dict(t=round(q, 3), m=m, line=lid, scene=sid))
                t += hi - lo
        scene_t.append(dict(id=sid, t=round(s0, 3), first=rows[firstrow]['t'], end=round(t, 3)))
    total = round(t + TAIL, 2)
    out = dict(total=total, rows=rows, marks=marks, words=words_out, scenes=scene_t)
    if write:
        os.makedirs('voice', exist_ok=True)
        json.dump(out, open('voice/timeline.json', 'w'), indent=0)
        a = np.zeros(int(total * SR) + SR, np.float32)
        cache, fd = {}, int(.008 * SR)
        for (tt, f, lo, hi) in parts:
            if f not in cache: cache[f] = load(f + '.mp3')
            seg = cache[f][int(lo * SR):int(hi * SR)].copy()
            # every recording gets the same loudness
            v = cache[f][np.abs(cache[f]) > .02]
            seg *= .12 / (np.sqrt((v ** 2).mean()) + 1e-6)
            seg[:fd] *= np.linspace(0, 1, fd)
            seg[-fd:] *= np.linspace(1, 0, fd)
            k = int(tt * SR)
            a[k:k + len(seg)] += seg
        w = wave.open('voice/voice_full.wav', 'wb')
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a[:int(total * SR)], -1, 1) * 32767).astype(np.int16).tobytes())
        w.close()
    return out


if __name__ == '__main__':
    import script
    if len(sys.argv) < 2 or sys.argv[1] not in ('record', 'timeline'): sys.exit(__doc__)
    if sys.argv[1] == 'record':
        if not record(script.SCENES): sys.exit('some recordings failed')
        align(script.SCENES)
    missing = [t[:60] for _, t in chunks(script.SCENES) if not os.path.exists(chunk_file(t) + '.json')]
    if missing: sys.exit(f'{len(missing)} chunks are not recorded/aligned yet (python voice.py record), e.g.: {missing[0]}')
    r = timeline(script.SCENES)
    nw = len(r['words'])
    print(f"total {int(r['total'] // 60)}:{r['total'] % 60:04.1f}  words {nw}")
    for s in r['scenes']: print(f"  {s['id']:10s} {s['t']:7.1f} - {s['end']:7.1f}  ({s['end'] - s['t']:5.1f}s)")
