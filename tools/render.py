"""Shots rendern, alle Frames parallel, nach out/.

  python tools/render.py e01_s03                 # nahezu verlustfrei: out/e01_s03.mkv (H.264 4:4:4, CRF 10)
  python tools/render.py folgen/e01              # alle Shots der Folge nacheinander
  python tools/render.py e01_s03 --preview       # schnelle Vorschau: out/e01_s03_preview.mp4 (4:2:0, halbe Größe)
  python tools/render.py e01_s03 --range 96:144  # nur ein Ausschnitt
  python tools/render.py e01_s03 --lossless      # FFV1, wirklich verlustfrei (sehr große Dateien)

Am Ende steht die CPU-Zeit pro Frame; die Bibel erlaubt unter 2,5 s, Ziel unter 1 s.
Hat der Shot eine Methode ton() -> (stereo float, samplerate), wird der Ton mitgerendert und angelegt
(out/<id>.wav, im Master als PCM, in der Vorschau als AAC); --stumm schaltet das ab.
"""
import os, sys, argparse, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.shot import resolve, warm, pool_render, OUT, W, H, FPS   # noqa: E402

BUDGET, TARGET = 2.5, 1.0


def encoder(fn, mode, w, h):
    vin = ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    vf = ['-vf', f'scale={w}:{h}:flags=area'] if (w, h) != (W, H) else []
    if mode == 'lossless':
        codec = ['-c:v', 'ffv1', '-level', '3', '-pix_fmt', 'gbrp', '-g', '1', '-slices', '4']
    elif mode == 'preview':
        codec = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
    else:
        codec = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv444p', '-colorspace', 'bt709',
                 '-color_primaries', 'bt709', '-color_trc', 'bt709']
    cmd = ['ffmpeg', '-v', 'error', '-y'] + vin + vf + codec + [fn]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def mux(shot, fn, mode):
    """Ton des Shots schreiben und an die Videodatei anlegen."""
    import numpy as np
    from scipy.io import wavfile
    x, sr = shot.ton()
    x = np.asarray(x)
    if x.ndim == 2 and x.shape[0] == 2 and x.shape[1] != 2:
        x = x.T                                       # audio.core rechnet (2, n), WAV braucht (n, 2)
    wav = os.path.join(OUT, f'{shot.id}.wav')
    wavfile.write(wav, sr, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    tmp = fn + '.tmp' + os.path.splitext(fn)[1]
    acodec = ['-c:a', 'aac', '-b:a', '192k'] if mode == 'preview' else ['-c:a', 'pcm_s16le']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', fn, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy']
                   + acodec + ['-shortest', tmp], check=True)
    os.replace(tmp, fn)


def parse_range(r, n):
    if not r:
        return 0, n
    a, _, b = r.partition(':')
    a = int(a) if a else 0
    b = int(b) if b else n
    if not 0 <= a < b <= n:
        raise SystemExit(f'--range {r} außerhalb 0:{n}')
    return a, b


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('shots', nargs='+', help='Shot-IDs, Shot-Dateien oder Folgen-Ordner')
    ap.add_argument('--range', help='Frames A:B (B exklusiv)')
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--preview', action='store_true', help='H.264 4:2:0 in halber Größe, zum Anschauen')
    g.add_argument('--lossless', action='store_true', help='FFV1 statt H.264 4:4:4 CRF 10')
    ap.add_argument('--raw', action='store_true', help='ohne Film-Finish')
    ap.add_argument('--stumm', action='store_true', help='Ton des Shots nicht anlegen')
    ap.add_argument('-j', type=int, default=os.cpu_count() or 1, help='Prozesse (Standard: alle Kerne)')
    a = ap.parse_args(argv)

    paths = [p for s in a.shots for p in resolve(s)]
    mode = 'preview' if a.preview else 'lossless' if a.lossless else 'master'
    os.makedirs(OUT, exist_ok=True)
    summary = []
    for path in paths:
        shot, t_setup = warm(path)
        f0, f1 = parse_range(a.range, shot.n)
        tag = '' if (f0, f1) == (0, shot.n) else f'_f{f0}-{f1}'
        suffix = {'preview': '_preview.mp4', 'lossless': '_lossless.mkv', 'master': '.mkv'}[mode]
        fn = os.path.join(OUT, f'{shot.id}{tag}{suffix}')
        w, h = (W // 2, H // 2) if mode == 'preview' else (W, H)

        enc = encoder(fn, mode, w, h)
        frames = list(range(f0, f1))
        cpu, t0 = [], time.time()
        try:
            for i, (f, img, c) in enumerate(pool_render(path, frames, a.j, finish=not a.raw), 1):
                enc.stdin.write(img.tobytes())
                cpu.append(c)
                if i % 48 == 0 or i == len(frames):
                    el = time.time() - t0
                    eta = el / i * (len(frames) - i)
                    print(f'\r{shot.id}: {i}/{len(frames)}  {i / el:.1f} fps  noch {eta / 60:.1f} min   ', end='', flush=True)
        finally:
            enc.stdin.close()
            rc = enc.wait()
        print()
        if rc != 0:
            raise SystemExit(f'ffmpeg-Fehler ({rc}) bei {fn}')
        if hasattr(shot, 'ton') and not a.stumm and (f0, f1) == (0, shot.n):
            mux(shot, fn, mode)
        mean, peak = sum(cpu) / len(cpu), max(cpu)
        flag = 'über Budget!' if mean > BUDGET else 'über Ziel' if mean > TARGET else 'ok'
        summary.append((shot.id, len(frames), mean, peak, flag))
        print(f'{shot.id}: {os.path.relpath(fn)}  setup {t_setup:.1f} s, {mean:.2f} s CPU/Frame '
              f'(Spitze {peak:.2f}) – {flag}, gesamt {time.time() - t0:.0f} s')

    if len(summary) > 1:
        tot = sum(n for _, n, *_ in summary)
        cpu_h = sum(n * m for _, n, m, *_ in summary) / 3600
        print(f'\n{len(summary)} Shots, {tot} Frames, {cpu_h:.2f} CPU-Stunden')
        for sid, n, m, p, fl in summary:
            if fl != 'ok':
                print(f'  {sid}: {m:.2f} s/Frame – {fl}')


if __name__ == '__main__':
    main()
