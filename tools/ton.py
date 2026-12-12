"""Ton eines Shots prüfen -> out/<id>.wav und qa/<id>/ton.png (Wellenform, Spektrogramm, Lautheit).

  python tools/ton.py e00_s01

Im Bild: oben die Wellenform (L und R), darunter das Spektrogramm bis 8 kHz, senkrechte Linien jede Sekunde,
unten die Kurzzeitlautheit (400 ms) in LUFS. Ausgabe auf der Konsole: Spitze, integrierte Lautheit,
lauteste und leiseste Sekunde. Die Bibel will für den Master −14 LUFS und Spitzen unter −1 dBTP;
ein einzelner Shot muss das nicht treffen, aber die Stille vor dem Schrecken muss man sehen.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.shot import resolve, load, QA, OUT, FPS   # noqa: E402
import numpy as np, cv2                              # noqa: E402
from scipy import signal                             # noqa: E402
from audio import core                               # noqa: E402

PW, WH, SH, LH = 1600, 140, 360, 120                 # Breite, Höhe Welle, Spektrogramm, Lautheit


def bild(x, sr, titel, pfad, marken=()):
    """Prüfbild für ein Stereo-Signal (2, n): Wellenform, Spektrogramm, Kurzzeitlautheit.
    marken: [(sekunde, text), ...] werden über dem Spektrogramm beschriftet. -> (integriert, Text)"""
    n = x.shape[1]; dur = n / sr
    img = np.full((WH * 2 + SH + LH + 40, PW, 3), 24, np.uint8)
    cols = np.linspace(0, n, PW + 1).astype(int)
    for ch in range(2):                              # Wellenform
        y0 = ch * WH
        for i in range(PW):
            seg = x[ch, cols[i]:cols[i + 1]]
            if len(seg):
                a, b = seg.min(), seg.max()
                cv2.line(img, (i, int(y0 + WH / 2 - b * WH / 2)), (i, int(y0 + WH / 2 - a * WH / 2)), (170, 190, 205), 1)
    f, t, Z = signal.stft(x.mean(0), fs=sr, nperseg=2048, noverlap=1536)
    S = 20 * np.log10(np.abs(Z[f <= 8000]) + 1e-9)
    S = np.clip((S - S.max() + 80) / 80, 0, 1)
    S = cv2.resize((S[::-1] * 255).astype(np.uint8), (PW, SH), interpolation=cv2.INTER_AREA)
    img[WH * 2:WH * 2 + SH] = cv2.applyColorMap(S, cv2.COLORMAP_MAGMA)
    I, stmax, mom = core.loudness(x) if sr == core.SR else (-99, -99, np.array([-99]))
    y0 = WH * 2 + SH
    for i in range(1, len(mom)):                     # Kurzzeitlautheit, -60..0 LUFS
        p0 = (int((i - 1) / len(mom) * PW), int(y0 + LH - np.clip((mom[i - 1] + 60) / 60, 0, 1) * LH))
        p1 = (int(i / len(mom) * PW), int(y0 + LH - np.clip((mom[i] + 60) / 60, 0, 1) * LH))
        cv2.line(img, p0, p1, (120, 210, 255), 1, cv2.LINE_AA)
    step = max(1, int(dur // 30) + 1)
    for s_ in range(0, int(dur) + 1, step):          # Sekundenlinien mit Frame-Nummer
        xx = int(s_ / dur * PW)
        cv2.line(img, (xx, 0), (xx, y0 + LH), (70, 70, 70), 1)
        cv2.putText(img, f'{s_}s f{int(s_ * FPS)}', (xx + 3, y0 + LH + 16), cv2.FONT_HERSHEY_SIMPLEX, .4, (190, 190, 190), 1)
    for k, (s_, txt_) in enumerate(marken):
        xx = int(s_ / dur * PW)
        cv2.line(img, (xx, WH * 2), (xx, y0), (255, 255, 255), 1)
        cv2.putText(img, txt_, (xx + 3, WH * 2 + 14 + 14 * (k % 2)), cv2.FONT_HERSHEY_SIMPLEX, .4, (255, 255, 255), 1, cv2.LINE_AA)
    tp = core.true_peak(x)
    txt = f'{titel}  {dur:.1f} s   Spitze {tp:.1f} dBTP   integriert {I:.1f} LUFS   kurzzeit max {stmax:.1f} LUFS'
    cv2.putText(img, txt, (6, img.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, .5, (230, 230, 230), 1, cv2.LINE_AA)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    cv2.imwrite(pfad, img)
    return I, txt


def check(path):
    shot = load(path)
    if not hasattr(shot, 'ton'):
        print(f'{shot.id}: kein ton()'); return
    x, sr = shot.ton()
    x = np.asarray(x, float)
    if x.ndim == 2 and x.shape[0] != 2:
        x = x.T                                       # (n, 2) -> (2, n)
    n = x.shape[1]; dur = n / sr
    os.makedirs(OUT, exist_ok=True)
    core.write_wav(os.path.join(OUT, f'{shot.id}.wav'), x)
    I, txt = bild(x, sr, shot.id, os.path.join(QA, shot.id, 'ton.png'))
    sec = [20 * np.log10(np.sqrt((x[:, int(i * sr):int((i + 1) * sr)] ** 2).mean()) + 1e-9) for i in range(int(dur))]
    print(txt)
    print('RMS pro Sekunde (dB): ' + ' '.join(f'{v:.0f}' for v in sec))
    print(f'-> out/{shot.id}.wav, qa/{shot.id}/ton.png')


if __name__ == '__main__':
    for spec in sys.argv[1:] or ['e00_s01']:
        for p in resolve(spec):
            check(p)
