"""Text-to-speech for the video engine, with three backends. voice.py uses it like this:

    import tts
    tts.say("Spoken text", "voice/rec/abc.mp3")    # writes an mp3
    tts.voice_tag()                                 # e.g. 'edge_en-US-GuyNeural_p0', used in cache file names

Settings come from the nearest .env file found walking up from the current folder (video folder -> WORKSPACE),
then from this file's folder; environment variables win over the .env file.

    VOICE_ENGINE   edge (FREE, default) | elevenlabs | ai33
    VOICE_ID       edge: a voice name such as en-US-GuyNeural (default), en-US-AndrewNeural, en-US-AndrewMultilingualNeural
                   elevenlabs / ai33: the voice id from your own account (no default - run the setup command)
    VOICE_RATE     edge only, e.g. +10%  or  -5%   (default +0%)
    VOICE_SPEED    elevenlabs (0.7 - 1.2) and ai33 (e.g. 1.1), default 1.0
    ELEVENLABS_API_KEY            elevenlabs key
    ELEVENLABS_MODEL              optional, default eleven_multilingual_v2
    AI33_API_KEY or AI33_KEY_FILE ai33.pro key, or a file that holds it

Command line (run inside the WORKSPACE or a video folder):
    python tts.py test "Hello there"      writes test.mp3 with the chosen backend
    python tts.py say OUT.mp3 "text"      writes OUT.mp3
    python tts.py voices                  lists voices of the chosen backend (edge: English voices)
    python tts.py tag                     prints voice_tag()
Keys are never printed.
"""
import asyncio, json, os, re, sys, time

EDGE_DEFAULT = 'en-US-GuyNeural'   # reliable; en-US-AndrewMultilingualNeural sounds richer but often sends no audio
ELEVEN_API = 'https://api.elevenlabs.io'
ELEVEN_MODEL = 'eleven_multilingual_v2'
AI33_API = 'https://api.ai33.pro'
UA = {'User-Agent': 'chess-monster-studio-tts'}
SETUP_HINT = 'run the setup command (/chess-monster-studio:setup) or scripts/setup_voice.py'


class TTSError(SystemExit):
    """a problem explained in one line (a SystemExit, so a script that does not catch it ends with just the message)"""


# ---------------------------------------------------------------- settings
def find_env(start=None):
    """nearest .env walking up from start (default: current folder), then from this file's folder"""
    for base in (start or os.getcwd(), os.path.dirname(os.path.abspath(__file__))):
        d = os.path.abspath(base)
        while True:
            p = os.path.join(d, '.env')
            if os.path.isfile(p): return p
            up = os.path.dirname(d)
            if up == d: break
            d = up
    return None


def read_env(path):
    """KEY=VALUE lines -> dict (comments, blank lines, 'export ' and quotes are handled)"""
    out = {}
    if not path or not os.path.isfile(path): return out
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line: continue
            k, v = line.split('=', 1)
            k = k.strip()
            if k.startswith('export '): k = k[7:].strip()
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'': v = v[1:-1]
            out[k] = v
    return out


KEYS = ('VOICE_ENGINE', 'VOICE_ID', 'VOICE_RATE', 'VOICE_SPEED', 'ELEVENLABS_API_KEY', 'ELEVENLABS_MODEL', 'AI33_API_KEY', 'AI33_KEY_FILE')


def settings(start=None):
    """the merged voice settings (.env, then environment variables on top)"""
    env_path = find_env(start)
    cfg = read_env(env_path)
    for k in KEYS:
        if os.environ.get(k): cfg[k] = os.environ[k]
    cfg['VOICE_ENGINE'] = (cfg.get('VOICE_ENGINE') or 'edge').strip().lower()
    cfg['_env'] = env_path
    if cfg['VOICE_ENGINE'] not in ('edge', 'elevenlabs', 'ai33'):
        raise TTSError(f"VOICE_ENGINE={cfg['VOICE_ENGINE']} is unknown: use edge, elevenlabs or ai33 ({SETUP_HINT})")
    return cfg


def _speed(cfg, lo, hi):
    raw = (cfg.get('VOICE_SPEED') or '1.0').strip()
    try: s = float(raw)
    except ValueError: raise TTSError(f'VOICE_SPEED={raw} is not a number (example: 1.1)')
    if not lo <= s <= hi: raise TTSError(f'VOICE_SPEED={s} is outside {lo} - {hi} for {cfg["VOICE_ENGINE"]}')
    return s


def _edge_voice(cfg):
    v = (cfg.get('VOICE_ID') or EDGE_DEFAULT).strip()
    if not re.fullmatch(r'[a-z]{2,3}-[A-Za-z]{2,4}(-[A-Za-z]+)*-\w+Neural', v):
        raise TTSError(f'VOICE_ID={v} is not an Edge voice name (example: {EDGE_DEFAULT}); {SETUP_HINT}')
    return v


def _edge_rate(cfg):
    r = (cfg.get('VOICE_RATE') or '+0%').strip().replace(' ', '')
    if re.fullmatch(r'\d+%', r): r = '+' + r
    if not re.fullmatch(r'[+-]\d{1,3}%', r): raise TTSError(f'VOICE_RATE={r} must look like +10% or -5%')
    return r


def _voice_id(cfg):
    v = (cfg.get('VOICE_ID') or '').strip()
    if not v: raise TTSError(f'VOICE_ID is not set for {cfg["VOICE_ENGINE"]}: {SETUP_HINT}')
    return v


def voice_tag(cfg=None):
    """short file-name-safe string, unique per backend + voice + speed"""
    cfg = cfg or settings()
    e = cfg['VOICE_ENGINE']
    if e == 'edge':
        raw = f"edge_{_edge_voice(cfg)}_{_edge_rate(cfg).replace('+', 'p').replace('-', 'm').replace('%', '')}"
    elif e == 'elevenlabs':
        raw = f"el_{_voice_id(cfg)}_{_speed(cfg, 0.7, 1.2):g}_{cfg.get('ELEVENLABS_MODEL') or ELEVEN_MODEL}"
    else:
        raw = f'ai33_{_voice_id(cfg)}_{_speed(cfg, 0.5, 2.0):g}'
    return re.sub(r'[^A-Za-z0-9._-]+', '_', raw)


# ---------------------------------------------------------------- helpers
def _finish(tmp, out):
    if not os.path.isfile(tmp) or os.path.getsize(tmp) < 200:
        raise TTSError('the voice service sent no audio')
    os.replace(tmp, out)
    return os.path.getsize(out)


def _requests():
    try:
        import requests
        return requests
    except ImportError:
        raise TTSError('python package requests is missing: pip install requests')


# ---------------------------------------------------------------- edge (free)
def _edge_say(text, out, cfg):
    try: import edge_tts
    except ImportError: raise TTSError('python package edge-tts is missing: pip install edge-tts')
    voice, rate = _edge_voice(cfg), _edge_rate(cfg)
    tmp = out + '.part'
    last = ''
    for i in range(6):
        try:
            asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(tmp))
            return _finish(tmp, out)
        except TTSError as e: last = str(e)
        except Exception as e:                                   # network drop, websocket error, no audio received
            msg = str(e)
            if 'voice' in msg.lower() and 'invalid' in msg.lower(): raise TTSError(f'Edge does not know the voice {voice}: {SETUP_HINT}')
            last = f'{type(e).__name__}: {msg[:150]}'
        if os.path.exists(tmp): os.remove(tmp)
        print(f'  edge voice: try {i + 1} failed ({last[:80]}), retrying', file=sys.stderr, flush=True)
        time.sleep(2 * (i + 1))
    raise TTSError(f'Edge voice failed 6 times ({last}). Check the internet connection and try again.')


def _edge_voices():
    import edge_tts
    vs = asyncio.run(edge_tts.list_voices())
    vs = sorted((v for v in vs if v.get('Locale', '').startswith('en-')), key=lambda v: (v['Locale'], v['ShortName']))
    for v in vs:
        tag = v.get('VoiceTag') or {}
        print(f"{v['ShortName']:42s} {v.get('Gender', ''):7s} {v['Locale']:6s} {', '.join(tag.get('VoicePersonalities') or [])}")
    print(f'{len(vs)} English voices. Default: {EDGE_DEFAULT}')


# ---------------------------------------------------------------- elevenlabs (paid, your own account)
def _eleven_key(cfg):
    k = (cfg.get('ELEVENLABS_API_KEY') or '').strip()
    if not k: raise TTSError(f'ELEVENLABS_API_KEY is not set: {SETUP_HINT}')
    return k


def _eleven_error(r):
    try:
        d = r.json().get('detail')
        msg = d.get('message') if isinstance(d, dict) else str(d)
    except Exception: msg = r.text[:200]
    if r.status_code == 401: return 'ElevenLabs refused the API key (401): set a new key with setup_voice.py key elevenlabs'
    if r.status_code == 404: return 'ElevenLabs does not know this VOICE_ID (404): check it in your ElevenLabs voice library'
    return f'ElevenLabs HTTP {r.status_code}: {(msg or "")[:200]}'


def _eleven_say(text, out, cfg):
    requests = _requests()
    key, voice, speed = _eleven_key(cfg), _voice_id(cfg), _speed(cfg, 0.7, 1.2)
    body = dict(text=text, model_id=cfg.get('ELEVENLABS_MODEL') or ELEVEN_MODEL)
    if abs(speed - 1.0) > 1e-6: body['voice_settings'] = dict(speed=speed)
    url = f'{ELEVEN_API}/v1/text-to-speech/{voice}'
    tmp, last = out + '.part', ''
    for i in range(5):
        try:
            r = requests.post(url, params=dict(output_format='mp3_44100_128'), json=body, timeout=180,
                              headers={'xi-api-key': key, 'Accept': 'audio/mpeg', **UA})
        except requests.RequestException as e:
            last = type(e).__name__
            time.sleep(3 * (i + 1))
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            last = f'HTTP {r.status_code}'
            time.sleep(5 * (i + 1))
            continue
        if r.status_code >= 400: raise TTSError(_eleven_error(r))
        with open(tmp, 'wb') as f: f.write(r.content)
        return _finish(tmp, out)
    raise TTSError(f'ElevenLabs gave up after 5 tries ({last})')


def _eleven_voices(cfg):
    requests = _requests()
    r = requests.get(f'{ELEVEN_API}/v1/voices', headers={'xi-api-key': _eleven_key(cfg), **UA}, timeout=60)
    if r.status_code >= 400: raise TTSError(_eleven_error(r))
    vs = r.json().get('voices', [])
    for v in vs:
        lab = ', '.join(f'{k}={x}' for k, x in (v.get('labels') or {}).items())
        print(f"{v.get('voice_id')} | {v.get('name')} | {v.get('category')} | {lab[:120]}")
    print(f'{len(vs)} voices in your ElevenLabs account')


# ---------------------------------------------------------------- ai33.pro (paid)
def _ai33_key(cfg):
    k = (cfg.get('AI33_API_KEY') or '').strip()
    if k: return k
    p = (cfg.get('AI33_KEY_FILE') or '').strip()
    if p:
        if not os.path.isfile(p): raise TTSError(f'AI33_KEY_FILE points to a file that does not exist: {p}')
        with open(p, encoding='utf-8-sig') as f: k = f.read().strip()
        if k: return k
    raise TTSError(f'AI33_API_KEY (or AI33_KEY_FILE) is not set: {SETUP_HINT}')


def _ai33_req(cfg, method, path, **kw):
    requests = _requests()
    last = ''
    for i in range(6):
        try:
            r = requests.request(method, AI33_API + path, headers={'xi-api-key': _ai33_key(cfg), **UA}, timeout=90, **kw)
        except requests.RequestException as e:
            last = type(e).__name__
            time.sleep(3 * (i + 1))
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            last = f'HTTP {r.status_code}'
            # a POST that may already have been accepted must not be sent (and paid for) twice, except when rate limited
            if method == 'POST' and r.status_code != 429: raise TTSError(f'ai33 {path}: {last} {r.text[:200]}')
            time.sleep(4 * (i + 1))
            continue
        if r.status_code == 401: raise TTSError('ai33.pro refused the API key (401): set a new key with setup_voice.py key ai33')
        if r.status_code >= 400: raise TTSError(f'ai33 {path}: HTTP {r.status_code} {r.text[:300]}')
        return r.json()
    raise TTSError(f'ai33 {path}: gave up ({last})')


def _ai33_say(text, out, cfg):
    requests = _requests()
    voice, speed = _voice_id(cfg), _speed(cfg, 0.5, 2.0)
    js = _ai33_req(cfg, 'POST', '/v3/text-to-speech', files={'text': (None, text), 'voice_id': (None, voice), 'speed': (None, str(speed)),
                                                               'with_transcript': (None, 'false')})
    tid = js.get('task_id')
    if not tid: raise TTSError('ai33: no task id in the answer: ' + json.dumps(js)[:200])
    t0 = time.time()
    while True:
        time.sleep(3)
        t = _ai33_req(cfg, 'GET', f'/v1/task/{tid}')
        if isinstance(t.get('data'), dict) and 'status' not in t: t = t['data']
        st = t.get('status')
        if st == 'done':
            md = t.get('metadata') or {}
            url = md.get('audio_url') or md.get('output_uri') or md.get('url') or t.get('audio_url') or t.get('output_uri')
            if not url: raise TTSError('ai33: task done but no audio link')
            a = requests.get(url, headers=UA, timeout=180)    # plain download: the key is not sent to the file host
            a.raise_for_status()
            tmp = out + '.part'
            with open(tmp, 'wb') as f: f.write(a.content)
            return _finish(tmp, out)
        if st in ('error', 'failed'): raise TTSError(f"ai33 task failed: {t.get('error_message')}")
        if time.time() - t0 > 900: raise TTSError('ai33 task took more than 15 minutes')


def _ai33_voices(cfg, query):
    js = _ai33_req(cfg, 'GET', '/v3/voices', params=query)
    for v in js.get('data', []):
        print(v.get('voice_id'), '|', v.get('name'), '|', v.get('language'), v.get('gender'), '|',
              ', '.join(map(str, v.get('tags') or []))[:120], '|', (v.get('description') or '')[:120].replace('\n', ' '))
    print(js.get('pagination'))


# ---------------------------------------------------------------- public
def say(text, out_mp3, cfg=None):
    """speak text into out_mp3 (written atomically); returns a small info dict"""
    text = (text or '').strip()
    if not text: raise TTSError('nothing to say: the text is empty')
    cfg = cfg or settings()
    d = os.path.dirname(os.path.abspath(out_mp3))
    os.makedirs(d, exist_ok=True)
    t0 = time.time()
    e = cfg['VOICE_ENGINE']
    n = {'edge': _edge_say, 'elevenlabs': _eleven_say, 'ai33': _ai33_say}[e](text, out_mp3, cfg)
    return dict(engine=e, tag=voice_tag(cfg), bytes=n, secs=round(time.time() - t0, 1))


def describe(cfg=None):
    """one line about the chosen voice, without keys"""
    cfg = cfg or settings()
    e = cfg['VOICE_ENGINE']
    if e == 'edge': return f'edge (free) voice {_edge_voice(cfg)} rate {_edge_rate(cfg)}'
    return f"{e} voice {cfg.get('VOICE_ID') or '(not set)'} speed {cfg.get('VOICE_SPEED') or '1.0'}"


def _main(a):
    cmd = a[0] if a else ''
    if cmd == 'test':
        cfg = settings()
        r = say(a[1] if len(a) > 1 else 'Hello! This is the voice of your chess monster channel.', 'test.mp3', cfg)
        print(f"test.mp3 written | {describe(cfg)} | {r['bytes']} bytes in {r['secs']} s")
    elif cmd == 'say':
        if len(a) < 3: raise TTSError('usage: python tts.py say OUT.mp3 "text"')
        r = say(a[2], a[1])
        print(f"{a[1]} written | {r['tag']} | {r['bytes']} bytes")
    elif cmd == 'voices':
        cfg = settings()
        e = cfg['VOICE_ENGINE']
        if e == 'edge': _edge_voices()
        elif e == 'elevenlabs': _eleven_voices(cfg)
        else: _ai33_voices(cfg, dict(x.split('=', 1) for x in a[1:] if '=' in x))
    elif cmd == 'tag': print(voice_tag())
    else: print(__doc__)


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    _main(sys.argv[1:])
