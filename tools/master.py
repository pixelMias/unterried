"""Master einer Folge: alle Shots in Reihenfolge, Ton auf −14 LUFS, Spitzen unter −1 dBTP, H.264 1080p24.

  python tools/master.py folgen/e01              # -> out/e01_master.mp4 (+ out/e01_master.wav, Bericht)
  python tools/master.py folgen/e01 --neu        # alle Shot-Master neu rendern
  python tools/master.py folgen/e01 --best       # H.264 mit preset slow statt veryfast (dauert 2–3-mal so lange)
  python tools/master.py folgen/e01 --nur-ton    # nur den Ton mischen und messen

Ablauf:
  1. Shots sNN.py der Folge in Reihenfolge. Fehlt out/<id>.mkv oder ist es älter als die Shot-Datei,
     wird der Shot-Master mit tools/render.py gerendert.
  2. Ton: pro Shot dessen ton() (sonst Stille), aneinandergehängt. Gibt es folgen/eNN/ton.py mit
     ton(plan) -> (2, n), wird dieser Folgen-Ton (z. B. Musik über mehrere Shots) dazugemischt;
     plan ist eine Liste von (id, erster Frame, Anzahl Frames).
  3. Lautheit: integriert auf −14 LUFS, danach True-Peak-Limiter auf −1,3 dBTP (Ziel: unter −1 dBTP).
  4. Bild: die Shot-Master hintereinander, umgewandelt nach yuv420p, CRF 16, dazu AAC 320 kbit/s.
"""
import os, sys, argparse, subprocess, importlib.util, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.shot import resolve, load, OUT, FPS   # noqa: E402
import numpy as np                               # noqa: E402
from audio import core                           # noqa: E402

ZIEL_LUFS, DECKE_DBTP = -14.0, -1.3


def shot_master(path, shot, neu):
    fn = os.path.join(OUT, f'{shot.id}.mkv')
    if neu or not os.path.exists(fn) or os.path.getmtime(fn) < os.path.getmtime(path):
        from tools import render
        render.main([path, '--stumm'])
    return fn


def folgen_ton(ordner, plan, n):
    p = os.path.join(ordner, 'ton.py')
    if not os.path.exists(p):
        return None
    spec = importlib.util.spec_from_file_location('folgen_ton', p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    x = np.asarray(m.ton(plan), float)
    out = np.zeros((2, n)); out[:, :min(n, x.shape[1])] = x[:, :n]
    return out


def mischen(paths, ordner):
    """-> (Ton (2, n) gemastert, Bericht, Plan)"""
    plan, teile = [], []
    f0 = 0
    for p in paths:
        s = load(p)
        n = int(round(s.n / FPS * core.SR))
        x = np.zeros((2, n))
        if hasattr(s, 'ton'):
            y, sr = s.ton()
            y = np.asarray(y, float)
            if y.shape[0] != 2: y = y.T
            if sr != core.SR:
                from scipy.signal import resample_poly
                y = resample_poly(y, core.SR, sr, axis=1)
            x[:, :min(n, y.shape[1])] = y[:, :n]
        teile.append(x); plan.append((s.id, f0, s.n)); f0 += s.n
    mix = np.concatenate(teile, axis=1)
    ft = folgen_ton(ordner, plan, mix.shape[1])
    if ft is not None:
        mix = mix + ft
    I0, _, _ = core.loudness(mix)
    if I0 <= -70:
        return mix, dict(hinweis='kein Ton'), plan
    I = I0
    for _ in range(3):                                # Pegel und Limiter abwechselnd, bis −14 LUFS sitzen
        mix = mix * core.db(ZIEL_LUFS - I)
        mix = mix * core.limiter_gain(mix, ceil_db=DECKE_DBTP)
        I, st, _ = core.loudness(mix)
        if abs(I - ZIEL_LUFS) < .2:
            break
    bericht = dict(lufs_vorher=round(I0, 1), lufs=round(I, 1), kurzzeit_max=round(st, 1),
                   true_peak=round(core.true_peak(mix), 2), lra=round(float(core.lra(mix)), 1) if mix.shape[1] > 3 * core.SR else None)
    return mix, bericht, plan


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folge', help='Ordner der Folge, z. B. folgen/e01')
    ap.add_argument('--neu', action='store_true', help='alle Shot-Master neu rendern')
    ap.add_argument('--best', action='store_true', help='preset slow statt veryfast')
    ap.add_argument('--nur-ton', action='store_true', help='nur Ton mischen und messen')
    a = ap.parse_args(argv)

    paths = resolve(a.folge)
    ordner = os.path.dirname(paths[0])
    name = os.path.basename(os.path.normpath(ordner))
    os.makedirs(OUT, exist_ok=True)

    mix, bericht, plan = mischen(paths, ordner)
    wav = os.path.join(OUT, f'{name}_master.wav')
    core.write_wav(wav, mix)
    frames = sum(n for _, _, n in plan)
    print(f'{name}: {len(plan)} Shots, {frames} Frames, {frames / FPS / 60:.0f}:{frames / FPS % 60:04.1f}')
    print('Ton:', json.dumps(bericht, ensure_ascii=False))
    if bericht.get('true_peak') is not None and bericht['true_peak'] > -1.0:
        print('WARNUNG: True Peak über −1 dBTP')
    if a.nur_ton:
        return

    liste = os.path.join(OUT, f'{name}_shots.txt')
    with open(liste, 'w') as fh:
        for p in paths:
            s = load(p)
            fh.write(f"file '{os.path.abspath(shot_master(p, s, a.neu))}'\n")
    fn = os.path.join(OUT, f'{name}_master.mp4')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste, '-i', wav,
           '-map', '0:v', '-map', '1:a', '-r', str(int(FPS)),
           '-c:v', 'libx264', '-preset', 'slow' if a.best else 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-c:a', 'aac', '-b:a', '320k', '-ar', str(core.SR), '-movflags', '+faststart', '-shortest', fn]
    subprocess.run(cmd, check=True)
    info = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_name,width,height,r_frame_rate',
                           '-of', 'compact', fn], capture_output=True, text=True).stdout.strip()
    # nachmessen, was wirklich in der Datei steckt (AAC kann über die Spitze schießen)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', fn, '-f', 'f32le', '-ac', '2', '-ar', str(core.SR), '-'],
                         capture_output=True, check=True).stdout
    dec = np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(float)
    bericht['datei_lufs'] = round(core.loudness(dec)[0], 1)
    bericht['datei_true_peak'] = round(core.true_peak(dec), 2)
    print('Datei:', f"{bericht['datei_lufs']} LUFS, {bericht['datei_true_peak']} dBTP"
          + ('  WARNUNG: über −1 dBTP' if bericht['datei_true_peak'] > -1.0 else ''))
    with open(os.path.join(OUT, f'{name}_master.json'), 'w') as fh:
        json.dump(dict(shots=plan, ton=bericht), fh, ensure_ascii=False, indent=1)
    print(f'-> {os.path.relpath(fn)}\n{info}')


if __name__ == '__main__':
    main()
