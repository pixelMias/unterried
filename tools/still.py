"""Standbilder für die Prüfschleife (Bibel, Schritt 2).

Pro Frame ein ganzes Bild plus 1:1-Ausschnitte von drei Stellen, als JPEG in qa/<shot-id>/.
Alte Prüfbilder dieses Shots werden vorher gelöscht.

  python tools/still.py e01_s03                 # 6 Frames gleichmäßig über den Shot
  python tools/still.py e01_s03 0 60 120        # bestimmte Frames
  python tools/still.py folgen/e01/s03.py -k 8 --crop 400,700 --crop 1500,300
  python tools/still.py e01_s03 --raw           # ohne Film-Finish (zum Vergleich)
"""
import os, sys, argparse, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.shot import resolve, warm, pool_render, even_frames, QA, W, H   # noqa: E402
import cv2   # noqa: E402

CROP_W, CROP_H = 640, 360
DEFAULT_CROPS = [(W // 2, H // 2), (W // 4, H * 2 // 3), (W * 3 // 4, H // 3)]


def crop_box(cx, cy):
    x0 = int(min(max(cx - CROP_W // 2, 0), W - CROP_W))
    y0 = int(min(max(cy - CROP_H // 2, 0), H - CROP_H))
    return x0, y0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('shot')
    ap.add_argument('frames', nargs='*', type=int, help='lokale Frame-Nummern (Standard: gleichmäßig verteilt)')
    ap.add_argument('-k', type=int, default=6, help='Anzahl gleichmäßig verteilter Frames (Standard 6)')
    ap.add_argument('--crop', action='append', default=[], help='Mittelpunkt eines 1:1-Ausschnitts x,y (mehrfach)')
    ap.add_argument('--raw', action='store_true', help='ohne Film-Finish')
    ap.add_argument('-j', type=int, default=os.cpu_count() or 1, help='Prozesse')
    ap.add_argument('-q', type=int, default=92, help='JPEG-Qualität')
    a = ap.parse_args(argv)

    for path in resolve(a.shot):
        shot, t_setup = warm(path)
        frames = a.frames or even_frames(shot.n, a.k)
        bad = [f for f in frames if not 0 <= f < shot.n]
        if bad:
            raise SystemExit(f'{shot.id}: Frames außerhalb 0..{shot.n - 1}: {bad}')
        crops = [tuple(int(v) for v in c.split(',')) for c in a.crop] or shot.qa_crops or DEFAULT_CROPS

        d = os.path.join(QA, shot.id)
        os.makedirs(d, exist_ok=True)
        for old in os.listdir(d):                       # alte Standbilder dieses Shots weg, Bögen bleiben
            if old.startswith('f') and old.endswith('.jpg'):
                os.remove(os.path.join(d, old))
        cpu, t0 = [], time.time()
        for f, img, c in pool_render(path, frames, a.j, finish=not a.raw):
            cpu.append(c)
            bgr = img[..., ::-1]
            cv2.imwrite(os.path.join(d, f'f{f:04d}.jpg'), bgr, [cv2.IMWRITE_JPEG_QUALITY, a.q])
            for i, (cx, cy) in enumerate(crops, 1):
                x0, y0 = crop_box(cx, cy)
                cv2.imwrite(os.path.join(d, f'f{f:04d}_c{i}.jpg'), bgr[y0:y0 + CROP_H, x0:x0 + CROP_W],
                            [cv2.IMWRITE_JPEG_QUALITY, a.q])
        print(f'{shot.id}: {len(frames)} Frames -> {os.path.relpath(d)}  '
              f'(setup {t_setup:.1f} s, {sum(cpu) / len(cpu):.2f} s CPU/Frame, gesamt {time.time() - t0:.1f} s)')


if __name__ == '__main__':
    main()
