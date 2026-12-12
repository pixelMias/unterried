"""Hörmuster der Geräusche aus audio.sfx -> out/geraeusche.wav (+ .mp3) und qa/geraeusche/ton.png.

  python tools/geraeusche.py            # alle Muster
  python tools/geraeusche.py glocke     # nur Muster, deren Name so beginnt

Jedes Muster ist ein kurzer Ausschnitt so, wie die Pilotfolge ihn braucht (Shot in Klammern). Zwischen den
Mustern 0,8 s Stille. Pegel je Muster wie in der Folge gedacht: Fernes leiser, Sensenhieb in s05 und Glocke
in s20 am lautesten. Gesamt auf −16 LUFS, Spitzen unter −1 dBTP.
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np                       # noqa: E402
from audio import sfx, core              # noqa: E402
from audio.core import SR                # noqa: E402
from tools.shot import QA, OUT           # noqa: E402
from tools.ton import bild               # noqa: E402

N = lambda s: int(s * SR)                # noqa: E731


def wind(d, g=1.0, seed=1):
    return sfx.wind(N(d), seed, staerke=g)


def muster():
    """[(name, beschreibung, signal, lufs), ...]"""
    m = []
    m.append(('glocke_nah', 'Glocke nah, harter Klöppel', sfx.glocke(N(7), .2, ferne=.2, haerte=.7), -20))
    m.append(('glocke_abend', 'Abendläuten fern (s11)', sfx.mischen([(sfx.glocke(N(9), sfx.laeuten(.3, 5), ferne=.8), 1), (wind(9), .35)], 1), -24))
    m.append(('glocke_nacht', 'nachts, ohne Läuter (s20)', sfx.glocke(N(9), .3, haerte=.15, verstimmt=.35, ferne=.65), -18))
    s04 = sfx.sense(N(6.5), sfx.takt(.4, 6, 1.6, seed=3), ferne=.85, pan=.3)
    m.append(('sense_fern', 'Sense fern im Wind (s03/s06)', sfx.mischen([(s04, 1), (wind(6.5), .3)], 1), -26))
    nah = sfx.sense(N(3.2), [.3], staerke=1.0)
    m.append(('sense_nah', 'Sensenhieb nah, trocken (s05)', nah, -16))
    m.append(('wetzen', 'Wetzstein an der Klinge', sfx.wetzen(N(3.2), .2, zuege=4), -22))
    tr = sfx.gang(.2, 6.2, .58, seed=4)
    st = np.linspace(1, .25, len(tr)); pn = np.linspace(.1, .5, len(tr))
    weg = sfx.schritte(N(6.6), tr, staerke=st, pan=pn, ferne=.3) + sfx.stroh(N(6.6), tr, staerke=.3) * .6
    m.append(('schritte_weg', 'Schritte auf Stoppeln entfernen sich, Garbe (s30)', weg, -22))
    tr2 = sfx.gang(.2, 6.0, .56, seed=5, stocken=(2.4, 3.6))
    m.append(('schritte_stocken', 'Schritte nah, stocken, gehen weiter (s33)', sfx.schritte(N(6.3), tr2, pan=-.1), -22))
    k = np.zeros((2, N(7.2)))
    k += sfx.knarren(N(7.2), .2, 1.1, art='angel', seed=41)
    k += sfx.knarren(N(7.2), 2.6, .9, art='holz', seed=42)
    k += sfx.knarren(N(7.2), 4.8, 1.4, art='bank', seed=43)
    m.append(('knarren', 'Türangel, Balken, Bank (s40, s17)', k, -24))
    m.append(('zither_s06', 'Motiv „Garbe“ leicht verstimmt (s06)', sfx.zither(N(4.2), .2, verstimmt=.6), -24))
    m.append(('zither_s11', 'einen Halbton zu tief (s11)', sfx.zither(N(4.2), .2, transponieren=-1, verstimmt=.3), -24))
    m.append(('zither_s42', 'richtig gestimmt (s42)', sfx.zither(N(5.0), .2, verstimmt=0), -24))
    return m


def main(filt=''):
    teile, marken, t = [], [], 0.0
    pause = np.zeros((2, N(.8)))
    for name, txt, x, lufs in muster():
        if not name.startswith(filt):
            continue
        x = np.asarray(x, float)
        I = core.loudness(x)[0]   # Muster müssen mindestens 3 s lang sein (Kurzzeitlautheit)
        x = x * core.db(lufs - I) * core.fade(x.shape[1], 0, .5)
        bild(x, SR, name, os.path.join(QA, 'geraeusche', name + '.png'))
        marken.append((t, name)); print(f'{t:6.1f} s  {name:18s} {txt}')
        teile += [x, pause]; t += x.shape[1] / SR + .8
    mix = np.concatenate(teile, 1)
    for _ in range(3):
        mix *= core.db(-16 - core.loudness(mix)[0])
        mix *= core.limiter_gain(mix, -1.3)
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(OUT, 'geraeusche.wav')
    core.write_wav(wav, mix)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-c:a', 'libmp3lame', '-b:a', '256k', wav[:-4] + '.mp3'], check=True)
    I, txt = bild(mix, SR, 'Geräusche e01', os.path.join(QA, 'geraeusche', 'ton.png'), marken)
    print(txt); print('-> out/geraeusche.wav, out/geraeusche.mp3, qa/geraeusche/ton.png')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '')
