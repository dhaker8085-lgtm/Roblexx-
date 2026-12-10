"""finish.py - joins the picture (out/silent.mp4) and the sound (out/mix.wav) into the final video in deliver/, then checks it
(black frames, frozen picture, loudness, peaks). Needs ffmpeg/ffprobe on PATH.
  python finish.py            -> deliver/<title>.mp4
  python finish.py --range    -> deliver/test_range.mp4 (out/range.mp4 from 'python render.py range A B' + the matching sound)"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
import theme as TH

LIMIT = 'aresample=192000,alimiter=limit=0.708:attack=2:release=60:level=disabled,aresample=48000'   # AAC stays below -2 dBTP


def final_name():
    """the file name of the finished video, made from theme.TITLE"""
    s = re.sub(r'[^A-Za-z0-9]+', '_', TH.TITLE).strip('_')
    return (s[:70].rstrip('_') or 'video') + '.mp4'


def dur(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                                capture_output=True, text=True, check=True).stdout)


def check(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-vf', 'blackdetect=d=0.15:pix_th=0.06,freezedetect=n=-58dB:d=1.2',
                        '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    log = r.stderr
    os.makedirs('qa', exist_ok=True)
    open('qa/final_check.log', 'w', encoding='utf8').write(log)
    probs = [l.strip() for l in log.splitlines() if re.search(r'black_start|freeze_start|rror|corrupt|Invalid', l)]
    lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', log)
    peak = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', log)
    print(f"{path}: {dur(path):.1f} s, {os.path.getsize(path) / 1e6:.0f} MB, loudness {lufs[-1] if lufs else '?'} LUFS, "
          f"true peak {peak[-1] if peak else '?'} dBFS, {len(probs)} problems found (qa/final_check.log)")
    for p in probs[:10]: print('  !', p)
    return not probs


if __name__ == '__main__':
    os.makedirs('deliver', exist_ok=True)
    if '--range' in sys.argv:
        rg = json.load(open('out/range.json'))
        out = 'deliver/test_range.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/range.mp4', '-ss', str(rg['start']), '-t', str(rg['end'] - rg['start']),
                        '-i', 'out/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', LIMIT, '-c:a', 'aac', '-b:a', '320k',
                        '-shortest', '-movflags', '+faststart', out], check=True)
        check(out)
        sys.exit()
    a, b = dur('out/silent.mp4'), dur('out/mix.wav')
    print(f'picture {a:.2f} s, sound {b:.2f} s')
    if abs(a - b) > .1: sys.exit('picture and sound have different lengths: run render.py full and audio.py again')
    out = 'deliver/' + final_name()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/silent.mp4', '-i', 'out/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', LIMIT, '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', 'out/final.tmp.mp4'], check=True)
    os.replace('out/final.tmp.mp4', out)
    sys.exit(0 if check(out) else 1)
