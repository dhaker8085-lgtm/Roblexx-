"""Small ai33.pro client. The key is read from the file named in AI33_KEY_FILE and is only ever sent to api.ai33.pro.
It is never printed, saved in this project, or sent to the server that hosts the finished audio.
  ai33.py credits | ai33.py voices PROVIDER [search words]"""
import os, sys, time
import requests

API = 'https://api.ai33.pro'


def _key():
    return open(os.environ['AI33_KEY_FILE'], encoding='utf8').read().strip()


def call(method, path, tries=4, **kw):
    key = _key()
    for k in range(tries):
        try:
            r = requests.request(method, API + path, headers={'xi-api-key': key, 'User-Agent': 'python-client'}, timeout=90, allow_redirects=False, **kw)
        except requests.RequestException as e:
            # a POST may have started a paid job already, so it is never sent twice
            if method != 'GET' or k == tries - 1:
                raise SystemExit(f'{method} {path}: {type(e).__name__}')
            time.sleep(3 + 3 * k)
            continue
        if r.status_code == 429 or (r.status_code >= 500 and method == 'GET'):
            if k < tries - 1:
                time.sleep(6 + 6 * k)
                continue
        if r.status_code != 200:
            raise SystemExit(f'{method} {path}: HTTP {r.status_code} {r.text[:300].replace(key, "***")}')
        return r.json()
    raise SystemExit(f'{method} {path}: gave up')


def credits():
    return call('GET', '/v1/credits')


def voices(provider, search='', page=1, size=100, **filters):
    return call('GET', '/v3/voices', params=dict(provider=provider, search=search, page=page, page_size=size, **filters))


def start(text, voice, speed=1.0):
    """Start one speech job (costs credits). Returns its task id."""
    js = call('POST', '/v3/text-to-speech', files={k: (None, v) for k, v in dict(text=text, voice_id=voice, speed=str(speed), with_transcript='false').items()})
    d = js.get('data') if isinstance(js.get('data'), dict) else {}
    tid = js.get('task_id') or d.get('task_id') or js.get('id')
    if not tid:
        raise SystemExit(f'no task id: {str(js)[:300]}')
    return tid


def wait(tid, out, limit=600):
    """Wait for a job, save its audio to `out`, return the credits it cost."""
    t0 = time.time()
    while time.time() - t0 < limit:
        time.sleep(2.5)
        t = call('GET', f'/v1/task/{tid}')
        if 'status' not in t and isinstance(t.get('data'), dict):
            t = t['data']
        st = t.get('status')
        if st == 'done':
            m = t.get('metadata') or {}
            url = m.get('audio_url') or m.get('output_uri') or m.get('url') or t.get('audio_url') or t.get('output_uri')
            if not url or not url.startswith('https://'):
                raise SystemExit(f'job {tid} finished without a safe audio link')
            a = requests.get(url, timeout=180)   # no key on this request
            a.raise_for_status()
            if len(a.content) < 1500:
                raise SystemExit(f'job {tid}: audio is too small')
            open(out, 'wb').write(a.content)
            return t.get('credit_cost')
        if st in ('error', 'failed', 'cancelled', 'canceled'):
            raise SystemExit(f'job {tid} failed: {t.get("error_message")}')
    raise SystemExit(f'job {tid} took too long')


if __name__ == '__main__':
    if sys.argv[1] == 'credits':
        print(credits())
    else:
        js = voices(sys.argv[2], ' '.join(sys.argv[3:]))
        print('total', (js.get('pagination') or {}).get('total'))
        for v in js.get('data', []):
            print(v.get('voice_id'), '|', v.get('name'), '|', v.get('gender'), v.get('age'), v.get('accent'), v.get('language'), '|', ','.join(map(str, (v.get('tags') or [])[:7])), '|', (v.get('description') or '')[:90])
