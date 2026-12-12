"""Geräusche der Serie als Bausteine (Bibel, Abschnitt „Ton“; Reihenfolge Schritt 4).

Alles ist reine Synthese mit festen Seeds, 48 kHz. Stereo-Rückgaben haben die Form (2, n) wie in audio.core.
Zeiten in Sekunden; für Zeitmarken in Frames gibt es fr() und frames_to_curve().

    from audio import sfx
    n = sfx.length(168)                           # 168 Frames
    w = sfx.wind(n, seed=1, staerke=sfx.duck(n, [(3.9, 4.75)], tiefe=.9))
    d = sfx.drone(n, seed=2, grund=55)
    l = sfx.laterne(helligkeit_pro_frame, seed=3)
    mix = sfx.mischen([(w, .25), (d, .12), (l, .16)])

Bausteine:
  wind       Grundrauschen 150–900 Hz in Böen, dazu ein leises Pfeifen; L/R dekorreliert
  gras       Rascheln: kurze, gefilterte Rauschkörner, Dichte und Panorama als Kurve
  drone      tiefe Schwebung aus wenigen Teiltönen, langsam atmend; optional Anschwellen
  laterne    Knistern und leises Zischen aus der Helligkeitskurve der Flamme (Frames)
  aufflammen weicher Flammenstoß mit tiefem Schlag, z. B. wenn die Laterne wieder angeht
Hilfen:
  duck       Hüllkurve „Stille vor dem Schrecken“: Bereiche absenken mit weichen Kanten
  mischen    Stems mit Pegeln addieren, Länge angleichen, auf Spitze normieren
  schnitt    harter Schnitt: ab Zeitpunkt t alles stumm (mit 5 ms Rampe gegen Knacken)
"""
import numpy as np
from scipy import signal
from . import core
from .core import SR, rng, bp, lp, hp, slow, smoothstep

FPS = 24.0


# ------------------------------------------------------------------ Zeit
def length(frames, fps=FPS):
    """Anzahl Samples für eine Anzahl Frames."""
    return int(round(frames / fps * SR))


def fr(frame, fps=FPS):
    """Frame -> Sekunden."""
    return frame / fps


def frames_to_curve(values, n, fps=FPS, glatt=.004):
    """Wert pro Frame (z. B. Helligkeit) -> Kurve pro Sample, an Frame-Grenzen leicht geglättet."""
    v = np.asarray(values, float)
    idx = np.minimum((np.arange(n) / SR * fps).astype(int), len(v) - 1)
    c = v[idx]
    k = max(1, int(glatt * SR))
    return np.convolve(c, np.ones(k) / k, mode='same')


def _t(n):
    return np.arange(n) / SR


def _norm(x):
    return x / (np.abs(x).max() + 1e-12)


# ------------------------------------------------------------------ Hilfen
def duck(n, bereiche, tiefe=.9, rampe=(.15, .03)):
    """Hüllkurve 1 -> (1 - tiefe) in den Bereichen [(t0, t1), ...]. Rampe (ein, aus) in Sekunden:
    langsam weg (die Stille kriecht), schnell zurück (der Schrecken kommt hart)."""
    t = _t(n); g = np.ones(n)
    for t0, t1 in bereiche:
        a = smoothstep((t - t0) / max(rampe[0], 1e-4) + 1) * (1 - smoothstep((t - t1) / max(rampe[1], 1e-4) + 1))
        g = np.minimum(g, 1 - tiefe * a)
    return g


def schnitt(x, t, rampe=.005):
    """Harter Schnitt mit dem Bild: ab t stumm."""
    n = x.shape[-1]
    return x * (1 - smoothstep((_t(n) - t) / rampe + 1))


def mischen(stems, spitze=.7):
    """[(signal, pegel), ...] -> Stereo (2, n), auf `spitze` normiert. Mono wird mittig verteilt."""
    n = max(s.shape[-1] for s, _ in stems)
    out = np.zeros((2, n))
    for s, g in stems:
        s = np.asarray(s, float)
        if s.ndim == 1:
            s = np.stack([s, s])
        out[:, :s.shape[-1]] += s * g
    return out / (np.abs(out).max() + 1e-12) * spitze


# ------------------------------------------------------------------ Wind
def wind(n, seed=1, staerke=1.0, boeen_hz=(.13, .07), pfeifen=.2, breite=1.0):
    """Wind übers Feld: Rauschen 150–900 Hz in Böen, leises Pfeifen 1,5–2,2 kHz, Stereo dekorreliert.
    staerke: Zahl oder Kurve pro Sample (z. B. duck()), wirkt auf alles."""
    t = _t(n)
    gust = .55 + .45 * np.sin(2 * np.pi * boeen_hz[0] * t + 1) * np.sin(2 * np.pi * boeen_hz[1] * t + .4)
    gust = gust * (1 + .25 * slow(n, .4, seed + 7))
    out = []
    for ch in range(2):
        base = _norm(bp(core.white(n, seed * 10 + ch), 150, 900))
        # Böen verschieben die Klangfarbe: stärker -> heller
        hi = _norm(bp(core.white(n, seed * 10 + 5 + ch), 600, 1600))
        x = base * gust + .35 * hi * np.clip(gust - .5, 0, 1) * 2
        out.append(x)
    whistle = _norm(bp(core.white(n, seed * 10 + 9), 1500, 2200)) * (.5 + .5 * np.sin(2 * np.pi * .21 * t))
    L = out[0] + pfeifen * whistle * .8
    R = out[1] * breite + out[0] * (1 - breite) + pfeifen * whistle
    return np.stack([L, R]) * staerke


# ------------------------------------------------------------------ Gras
def gras(n, seed=2, dichte=40.0, pan=0.0, hell=(1800, 5200), staerke=1.0):
    """Rascheln: kurze Rauschkörner (3–12 ms). dichte: Körner pro Sekunde (Zahl oder Kurve);
    pan: -1..1 (Zahl oder Kurve), z. B. ein Rascheln, das gegen den Wind wandert."""
    r = rng(seed)
    d = np.broadcast_to(np.asarray(dichte, float), (n,)) if np.ndim(dichte) else np.full(n, float(dichte))
    x = np.zeros(n)
    i = 0
    while i < n:
        rate = max(d[i], 1e-3)
        i += int(r.exponential(SR / rate))
        if i >= n:
            break
        L = int(SR * r.uniform(.003, .012))
        if i + L >= n:
            break
        env = np.sin(np.linspace(0, np.pi, L)) ** 2
        x[i:i + L] += r.standard_normal(L) * env * r.uniform(.25, 1.0)
    x = _norm(bp(x, hell[0], hell[1])) * staerke
    p = np.asarray(pan, float)
    return core.pan2(x, p if p.ndim else float(p))


# ------------------------------------------------------------------ Drone
def drone(n, seed=3, grund=55.0, schwebung=.6, quinte=True, anschwellen=None, atem_hz=.05):
    """Tiefer Drone: Grundton, leicht verstimmter Zwilling (Schwebung), optional Quinte, etwas
    gefiltertes Rauschen als Luft. anschwellen: Kurve pro Sample (z. B. 1 -> 1,6 nach dem Schrecken)."""
    t = _t(n)
    atem = 1 + .15 * slow(n, atem_hz * 2, seed + 1)
    ph = rng(seed).uniform(0, 2 * np.pi, 4)
    x = (.5 * np.sin(2 * np.pi * grund * t + ph[0])
         + .35 * np.sin(2 * np.pi * (grund + schwebung) * t + ph[1])
         + (.2 * np.sin(2 * np.pi * grund * 1.498 * t + ph[2]) if quinte else 0)
         + .08 * np.sin(2 * np.pi * grund * 2.01 * t + ph[3]))
    luft = _norm(lp(bp(core.white(n, seed + 5), 40, 400), 200)) * .06
    x = (x + luft) * atem
    if anschwellen is not None:
        x = x * anschwellen
    x = x * smoothstep(t / 2.5)                                   # nie hart einsetzen
    return core.pan2(x, 0.0) * .7 + np.stack([luft, -luft]) * .3   # Luft etwas breit


# ------------------------------------------------------------------ Laterne
def laterne(helligkeit, seed=4, fps=FPS, n=None, zischen=.25):
    """Laterne aus der Helligkeitskurve der Flamme (ein Wert pro Frame, 0 = aus).
    Knistern: ruhig selten, beim Stottern (große Sprünge von Frame zu Frame) dicht, aus = still.
    Zischen: leises Rauschen, so hell wie die Flamme. -> Stereo (2, n), leicht links (wie die Laterne im Bild)."""
    h = np.asarray(helligkeit, float)
    n = n or length(len(h), fps)
    r = rng(seed)
    crack = np.zeros(n)
    unruhe = np.abs(np.diff(h, prepend=h[:1]))
    for fr_, b in enumerate(h):
        if b <= 0:
            continue
        rate = 5 + 300 * unruhe[fr_]                               # pro Sekunde
        for _ in range(r.poisson(rate / fps)):
            i = int((fr_ + r.random()) / fps * SR); L = int(SR * .004)
            if i + L < n:
                crack[i:i + L] += r.standard_normal(L) * np.exp(-np.arange(L) / (L / 4)) * r.uniform(.3, 1) * min(b, 1)
    crack = _norm(hp(crack, 1800))
    flame = frames_to_curve(np.clip(h, 0, 1.2), n, fps)
    hiss = _norm(bp(core.white(n, seed + 1), 2500, 7000)) * flame * zischen
    x = crack + hiss
    return core.pan2(x, -.15)


def aufflammen(n, t, seed=5, schlag=.55, stoss=.25):
    """Die Flamme fängt sich wieder: weicher Stoß (Tiefpass-Rauschen, 90 ms) und tiefer Schlag (48 Hz, abfallend)."""
    tt = np.clip(_t(n) - t, 0, None); on = _t(n) >= t
    whump = _norm(lp(core.white(n, seed), 400)) * on * np.exp(-tt / .09)
    thud = on * np.sin(2 * np.pi * (48 * tt - 12 * tt * tt)) * np.exp(-tt / .35)
    return core.pan2(stoss * whump + schlag * thud, 0.0)
