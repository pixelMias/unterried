"""Prüfbögen für die Prüfschleife, als JPEG in qa/<shot-id>/.

  python tools/sheet.py e01_s03                  # Übersicht: 12 Frames gleichmäßig über den Shot
  python tools/sheet.py e01_s03 --strip 96 8     # Bewegung: 8 Frames ab f96 plus Differenzen (Schritt 5)
  python tools/sheet.py e01_s03 --check          # Squint-Test und Handy bei halber Helligkeit (Schritte 4 und 6)
  python tools/sheet.py folgen/e01 -k 4          # alle Shots einer Folge, je eine Übersicht

Die Beschriftung ist nur für den Prüfbogen; im Film selbst gibt es keine Schrift.
"""
import os, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.shot import resolve, warm, pool_render, even_frames, QA, W, H, FPS   # noqa: E402
import numpy as np, cv2   # noqa: E402

BG = (24, 22, 26)           # BGR, Bogenhintergrund
INK = (200, 205, 214)


def label(img, text, x=8, y=22):
    if text:
        (tw, th), base = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, .55, 1)
        cv2.rectangle(img, (x - 4, y - th - 5), (x + tw + 4, y + base + 2), BG, -1)
        cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, .55, INK, 1, cv2.LINE_AA)
    return img


def tile(rgb, w):
    h = round(w * H / W)
    return cv2.resize(rgb[..., ::-1], (w, h), interpolation=cv2.INTER_AREA)


def grid(tiles, cols, gap=6, title=None):
    th, tw = tiles[0].shape[:2]
    rows = (len(tiles) + cols - 1) // cols
    top = 34 if title else 0
    out = np.full((top + rows * (th + gap) + gap, cols * (tw + gap) + gap, 3), BG, np.uint8)
    if title:
        label(out, title, gap + 2, 24)
    for i, t in enumerate(tiles):
        r, c = divmod(i, cols)
        y, x = top + gap + r * (th + gap), gap + c * (tw + gap)
        out[y:y + th, x:x + tw] = t
    return out


def tc(f):
    s, ff = divmod(f, FPS)
    return f'f{f}  {s // 60:d}:{s % 60:02d}:{ff:02d}'


def squint(rgb, w):
    """Unscharf und in 5 Werte gestuft: Sind 3-5 klare Wertmassen zu sehen?"""
    L = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    small = cv2.resize(L, (w // 4, round(w * H / W) // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 2.5)
    lo, hi = np.percentile(small, (1, 99))
    hi = max(hi, lo + 48)             # fast einheitliche Bilder nicht zu Scheinkontrast aufziehen
    q = np.clip((small.astype(np.float32) - lo) / (hi - lo), 0, .999)
    q = (np.floor(q * 5) / 4 * 255).astype(np.uint8)
    q = cv2.resize(q, (w, round(w * H / W)), interpolation=cv2.INTER_NEAREST)
    return cv2.cvtColor(q, cv2.COLOR_GRAY2BGR)


def phone(rgb, w, pw=360):
    """Handygröße (ca. 360 px breit) bei halber Helligkeit, auf Kachelbreite hochgezogen."""
    s = cv2.resize(rgb, (pw, round(pw * H / W)), interpolation=cv2.INTER_AREA)
    s = (s.astype(np.float32) * .5).astype(np.uint8)
    t = np.full((round(w * H / W), w, 3), BG, np.uint8)
    y, x = (t.shape[0] - s.shape[0]) // 2, (w - pw) // 2
    t[y:y + s.shape[0], x:x + pw] = s[..., ::-1]
    return t


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('shot')
    ap.add_argument('-k', type=int, default=None, help='Anzahl Frames (Übersicht 12, --check 4)')
    ap.add_argument('--strip', nargs='+', type=int, metavar=('START', 'COUNT'), help='aufeinanderfolgende Frames ab START (COUNT Standard 8)')
    ap.add_argument('--check', action='store_true', help='Squint-Test und Handy-Lesbarkeit')
    ap.add_argument('--raw', action='store_true', help='ohne Film-Finish')
    ap.add_argument('-j', type=int, default=os.cpu_count() or 1)
    a = ap.parse_args(argv)

    for path in resolve(a.shot):
        shot, _ = warm(path)
        d = os.path.join(QA, shot.id)
        os.makedirs(d, exist_ok=True)
        fin = not a.raw

        if a.strip:
            start = a.strip[0]
            count = a.strip[1] if len(a.strip) > 1 else 8
            frames = [f for f in range(start, start + count) if 0 <= f < shot.n]
            if not frames:
                raise SystemExit(f'{shot.id}: --strip außerhalb 0..{shot.n - 1}')
            imgs = [img for _, img, _ in pool_render(path, frames, a.j, fin)]
            tw = 400
            top = [label(tile(im, tw), f'f{f}') for f, im in zip(frames, imgs)]
            # Differenz zum vorigen Frame, ohne Finish gerechnet (sonst sieht man nur Korn und Bildstand),
            # verstärkt: zeigt, was sich bewegt und ob es ruckt oder schwimmt
            rawi = imgs if not fin else [img for _, img, _ in pool_render(path, frames, a.j, False)]
            diffs = [np.zeros_like(top[0])]
            for p, q in zip(rawi[:-1], rawi[1:]):
                dd = cv2.absdiff(p, q).max(axis=2).astype(np.float32) * 6
                diffs.append(tile(np.repeat(np.clip(dd, 0, 255).astype(np.uint8)[..., None], 3, -1), tw))
            diffs = [label(t, 'Differenz x6' if i else '') for i, t in enumerate(diffs)]
            out = grid(top + diffs, len(frames), title=f'{shot.id}  Bewegung f{frames[0]}-f{frames[-1]}, ohne Finish (kein Korn, kein Bildstand)')
            fn = os.path.join(d, f'strip_f{frames[0]:04d}.jpg')

        elif a.check:
            frames = even_frames(shot.n, a.k or 4)
            tw = 520
            tiles = []
            for f, im, _ in pool_render(path, frames, a.j, fin):
                tiles += [label(tile(im, tw), tc(f)), label(squint(im, tw), 'Squint: 5 Werte'), label(phone(im, tw), 'Handy, halbe Helligkeit')]
            out = grid(tiles, 3, title=f'{shot.id}  Squint-Test und Lesbarkeit')
            fn = os.path.join(d, 'check.jpg')

        else:
            frames = even_frames(shot.n, a.k or 12)
            tw = 480
            tiles = [label(tile(im, tw), tc(f)) for f, im, _ in pool_render(path, frames, a.j, fin)]
            out = grid(tiles, 4 if len(tiles) > 6 else 3, title=f'{shot.id}  {shot.n} Frames, {shot.n / FPS:.1f} s')
            fn = os.path.join(d, 'sheet.jpg')

        cv2.imwrite(fn, out, [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(f'{shot.id}: {os.path.relpath(fn)}')


if __name__ == '__main__':
    main()
