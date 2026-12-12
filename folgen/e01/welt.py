"""Gemeinsames der Folge e01 „Die letzte Garbe“: Zeitplan, durchgehender Ton der Akte, Tafeln, Schwarzbild.

Die Shots laden das Modul mit welt = sfx-unabhängigem importlib (siehe unten in jedem Shot). Werte hier
ändern heißt: alle Shots der Folge ändern sich mit.
"""
import functools
import numpy as np
from audio import sfx, core
from audio.core import SR
from engine import schrift
from engine.paint import rgb

# Shot -> (erster Frame der Folge, Anzahl Frames), nach SHOTLIST.md
PLAN = {}
_n = [('s01', 72), ('s02', 192), ('s03', 36), ('s04', 144), ('s05', 48)]
_f = 0
for _id, _k in _n:
    PLAN['e01_' + _id] = (_f, _k); _f += _k
AKT0 = _f                                           # 492 Frames, 20,5 s

SCHWARZ = rgb('#0a090d')                            # nie reines Schwarz (Bibel); das Finish hebt es noch an
PAPIER = '#17141a'
MONDGRAU = '#c9cfdc'


def schwarz():
    return np.ones((1080, 1920, 3), np.float32) * SCHWARZ


def ausschnitt(x, shot_id):
    """Den Teil eines Akt-Tons, der zum Shot gehört."""
    f0, k = PLAN[shot_id]
    a, b = sfx.length(f0), sfx.length(f0 + k)
    return np.ascontiguousarray(x[:, a:b])


# ---------------------------------------------------------------- Ton Akt 0 (Kaltstart)
@functools.lru_cache(1)
def ton_akt0():
    """Kaltstart als ein Stück: Wind blendet aus der Stille ein, ferne Sense, Wind fällt weg vor dem
    Schnitt in s05, dort ein naher Sensenhieb, der einzige laute Ton. Absolute Pegel, nicht normiert:
    der Master gleicht die ganze Folge an."""
    n = sfx.length(AKT0)
    t = np.arange(n) / SR
    g = lambda sid, f: sfx.fr(PLAN[sid][0] + f)                          # noqa: E731  lokaler Frame -> Akt-Sekunde
    aus = g('e01_s04', 96)
    huelle = core.smoothstep(t / 2.6) * (1 - core.smoothstep((t - aus) / .9 + .5))   # ein, dann weg
    wind = sfx.wind(n, seed=101, staerke=huelle, pfeifen=.32, boeen_hz=(.09, .05))
    hiebe = [g('e01_s01', 40), g('e01_s02', 60), g('e01_s02', 99), g('e01_s02', 140)]
    fern = sfx.sense(n, hiebe, seed=102, staerke=[.8, 1, .9, 1], ferne=.9, pan=[.35, .3, .32, .3])
    nah = sfx.sense(n, [g('e01_s05', 24)], seed=103, staerke=1.0, ferne=.0, pan=-.05)
    return wind * .045 + fern * .11 + nah * .55


# ---------------------------------------------------------------- Tafeln
@functools.lru_cache(1)
def papier():
    return schrift.papier(PAPIER, seed=7)


def tafel(zeilen, f, cy=500, xh=56, seed=1):
    """Texttafel: Mondlicht-Grau, trocken aufs dunkle Papier gemalt; die Schrift zittert auf Dreiern."""
    a, d = schrift.maske(zeilen, 960, cy, xh, f=f // 3, seed=seed, daten=True)
    return schrift.auftragen(papier(), a, MONDGRAU, seed=3 + seed, daten=d).astype(np.float32)
