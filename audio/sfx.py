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
  glocke     Glocke der Kapelle: Teiltöne als Dubletten, Klöppel hart oder weich, laeuten() für Schlagfolgen
  sense      Sensenhiebe (Luftzug, Halme, Klinge), takt() für den Rhythmus; wetzen() mit dem Stein
  schritte   Schritte auf Stoppeln oder Erde, gang() für die Zeitpunkte; stroh() für eine getragene Garbe
  knarren    Haftreibung durch Holzkörper: 'holz' (Balken, Tor), 'bank', 'angel' (Türangel)
  zither     Motiv „Garbe“ (drei Töne), transponierbar, verstimmt 0 … 1; zither_ton() für einzelne Töne
Hilfen:
  raum       Entfernung im Freien (ferne 0 … 1): Höhen, Direktschall, Talnachhall, Echo vom Hang
  duck       Hüllkurve „Stille vor dem Schrecken“: Bereiche absenken mit weichen Kanten
  mischen    Stems mit Pegeln addieren, Länge angleichen, auf Spitze normieren
  schnitt    harter Schnitt: ab Zeitpunkt t alles stumm (mit 5 ms Rampe gegen Knacken)
"""
import numpy as np
from scipy import signal
from . import core
from .core import SR, rng, bp, lp, hp, slow, smoothstep, fade, db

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


# ================================================================== Pilot e01: Glocke, Sense, Schritte, Holz, Zither
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import inst as _inst                                              # noqa: E402  (The Last Page, importiert core ohne Paket)


def _st(x):
    x = np.asarray(x, float)
    return np.stack([x, x]) if x.ndim == 1 else x


def _add(out, x, t, g=1.0):
    """x (Mono oder Stereo) ab Sekunde t in out (2, n) addieren; was hinten übersteht, fällt weg."""
    x = _st(x); i = int(round(t * SR)); n = out.shape[1]
    a, b = max(i, 0), min(n, i + x.shape[1])
    if b > a:
        out[:, a:b] += g * x[:, a - i:b - i]
    return out


def _per(v, k, i):
    """Zahl oder Liste: Wert für das i-te Ereignis."""
    return float(v[i % len(v)]) if np.ndim(v) else float(v)


def _modes(n, f, a, t60, seed, att=0.0, phase=None):
    return _inst.modes(n, f, a, t60, seed, att, phase)


# ------------------------------------------------------------------ Raum im Freien
_RT_TAL = np.array([2.6, 2.6, 2.4, 2.1, 1.8, 1.5, 1.2, .9, .6, .4])     # Oktavbänder 31,5 Hz … 16 kHz


def raum(x, ferne=0.0, seed=40, nachhall=1.0, echo=1.0):
    """Entfernung im Freien. ferne 0 (nah, trocken) … 1 (weit über das Feld): weniger Höhen, weniger
    Direktschall, mehr Nachhall vom Tal und ein spätes, dumpfes Echo vom Hang (~0,7 s).
    Der Pegel bleibt grob gleich; wie laut etwas ist, entscheidet die Mischung."""
    x = _st(x); n = x.shape[1]
    fc = float(np.exp(np.log(15000) * (1 - ferne) + np.log(1700) * ferne))
    dry = lp(x, fc, 2) if ferne > .02 else x
    ir = core.late_ir(seed, _RT_TAL * (.7 + .5 * ferne), 3.2, onset=.02 + .05 * ferne, pre=.01 + .05 * ferne)
    src = lp(x.mean(0), max(fc * .8, 1500), 2)
    wet = np.stack([core.conv(src, ir[c])[:n] for c in range(2)])
    out = dry * (1 - .82 * ferne) + wet * nachhall * (.10 + .55 * ferne)
    if echo and ferne > .2:
        for d, g, p in ((.68, .32, .5), (1.17, .16, -.4)):
            k = int(d * SR)
            if k < n:
                e = lp(src[:n - k], 1400, 2) * g * echo * ferne
                out[:, k:] += core.pan2(e, p)
    return out


# ------------------------------------------------------------------ Glocke der Kapelle
# Teiltöne einer kleinen Dorfglocke, bezogen auf die Prime: Unterton, Prime, kleine Terz, Quinte, Oktave
# (Schlagton), dann die Mixtur. Amplitude und Nachklang (t60, s) je Teilton.
_GLOCKE = np.array([
    # Verhältnis, Amplitude, t60
    [.500, .55, 32.0], [1.000, .42, 15.0], [1.187, .50, 11.0], [1.502, .18, 6.5], [2.000, .62, 8.0],
    [2.512, .26, 4.2], [2.662, .22, 3.6], [3.011, .15, 3.0], [4.105, .10, 2.0], [5.420, .06, 1.4],
    [6.810, .04, 1.0], [8.300, .025, .7]])


def _glockenschlag(dauer, prime, haerte, verstimmt, seed):
    r = rng(seed); n = int(dauer * SR)
    ra, a, t60 = _GLOCKE.T
    ra = ra * 2 ** (verstimmt * r.normal(0, 18, len(ra)) / 1200)     # alte, unsaubere Glocke
    a = a * (1 + (haerte - .5) * np.linspace(-.6, 1.4, len(a)))       # harter Klöppel: helle Mixtur
    a = np.clip(a, .005, None)
    out = []
    for ch in range(2):
        rc = rng(seed * 7 + ch)
        f, aa, tt = [], [], []
        for k in range(len(ra)):                                     # jeder Teilton als Dublette: das „Wauen“
            d = rc.uniform(.02, .12) * (1 + ra[k])                    # Schwebung über Sekunden, nicht pumpend
            s = rc.uniform(.68, .88)
            f += [prime * ra[k] - d / 2, prime * ra[k] + d / 2]
            aa += [a[k] * s, a[k] * (1 - s)]
            tt += [t60[k] * rc.uniform(.9, 1.1)] * 2
        x = _modes(n, f, aa, tt, seed * 7 + ch, att=.0012)
        q = int(.05 * SR); tq = np.arange(q) / SR                    # Anschlag: Metall auf Metall
        hit = _modes(q, rc.uniform(2500, 9000, 24), rc.uniform(.2, 1, 24), rc.uniform(.03, .2, 24), seed + 50 + ch)
        hit += hp(core.white(q, seed + 60 + ch), 2500) * np.exp(-tq / .003) * .6
        x[:q] += hit * (.05 + .25 * haerte)
        out.append(x)
    return np.stack(out) / np.abs(out).max() * fade(n, 0, 1.5)


def laeuten(t0, schlaege=8, periode=1.25, seed=0):
    """Schläge einer schwingenden Glocke: abwechselnd die nahe und die ferne Flanke, kaum hörbar unregelmäßig.
    -> [(t, stärke), ...] für glocke()."""
    r = rng(seed + 900)
    return [(t0 + i * periode + r.normal(0, .025), (1.0 if i % 2 == 0 else .78) * r.uniform(.93, 1.0))
            for i in range(schlaege)]


def glocke(n, schlaege, seed=11, prime=330.0, haerte=.6, verstimmt=0.0, ferne=.6, nachklang=14.0, pan=.0):
    """Die Glocke der Kapelle. schlaege: Zeit oder [t, …] oder [(t, stärke), …] (z. B. laeuten()).
    haerte: 0 weich (ohne Klöppel, „niemand läutet“) … 1 harter Klöppel; verstimmt 0 … 1 (alte Glocke);
    ferne wie raum(); nachklang: Länge eines Schlags in s. -> Stereo (2, n)."""
    if np.isscalar(schlaege):
        schlaege = [schlaege]
    schlaege = [(s, 1.0) if np.isscalar(s) else s for s in schlaege]
    var = [_glockenschlag(nachklang, prime, haerte * (1 - .15 * v), verstimmt, seed + v) for v in range(2)]
    out = np.zeros((2, n))
    for i, (t, g) in enumerate(schlaege):
        _add(out, var[i % 2], t, g ** 1.3)
    out = raum(out, ferne, seed + 3)
    return core.pan2(out.mean(0), pan) * .5 + out * .5 if pan else out


# ------------------------------------------------------------------ Sense
def takt(t0, t1, periode=1.6, jitter=.04, seed=0):
    """Gleichmäßige Zeitpunkte von t0 bis vor t1 (Sensenhiebe, Schritte), menschlich leicht unruhig."""
    r = rng(seed + 700); out = []; t = t0
    while t < t1:
        out.append(t + r.normal(0, jitter * periode))
        t += periode
    return out


_KLINGE = np.array([2290., 3710., 5240., 7980., 10450.])


def _hieb(seed, staerke=1.0):
    r = rng(seed); L = r.uniform(.40, .50); n = int((L + .7) * SR); t = np.arange(n) / SR
    u = np.clip(t / L, 0, 1)
    # Luft: Rauschen mit gleitendem Band, vorn steigend, hinten fallend
    fc = (450 + 2900 * np.sin(np.pi * u ** 1.3) ** 2) * r.uniform(.9, 1.1)
    env = np.sin(np.pi * u ** .8) ** 2 * (t < L)
    nz = core.white(n, seed + 1)
    swish = core.svf(nz, fc, 3.2) + .35 * core.svf(nz, fc * 2.1, 4.0)      # Band mit leiser Oktave: das Pfeifen der Klinge
    swish = swish * env
    # Schnitt: dichtes Knacken der Halme im Mittelteil
    cut = np.zeros(n); c0, c1 = .38 * L, .72 * L
    for _ in range(int(r.uniform(90, 140) * staerke)):
        i = int(r.uniform(c0, c1) * SR); k = int(r.uniform(.0005, .002) * SR)
        cut[i:i + k] += r.standard_normal(k) * r.uniform(.2, 1)
    cut = hp(cut, 1800) * .9
    # Klinge: leiser metallischer Nachklang ab der Schnittmitte
    i0 = int(.55 * L * SR)
    ring = np.zeros(n)
    ring[i0:] = _modes(n - i0, _KLINGE * r.uniform(.98, 1.02), [.5, .35, .25, .15, .08],
                       [.55, .45, .35, .25, .18], seed + 2, att=.002)
    x = _norm(swish) * .85 + _norm(cut) * .4 * staerke + _norm(ring) * .14
    return x * fade(n, .002, .3)


def sense(n, hiebe, seed=21, staerke=1.0, ferne=.0, pan=.0):
    """Sensenhiebe zu den Zeiten hiebe (Liste, z. B. takt(0, 8, 1.6)). Jeder Hieb: Luftzug mit gleitendem
    Band, Knacken der Halme, leiser Klang der Klinge. staerke, pan: Zahl oder Liste pro Hieb."""
    out = np.zeros((2, n))
    for i, t in enumerate(np.atleast_1d(hiebe)):
        x = _hieb(seed * 31 + i, _per(staerke, 0, i))
        _add(out, core.pan2(x, _per(pan, 0, i)), t)
    return raum(out, ferne, seed + 4)


def wetzen(n, t, seed=22, zuege=4, abstand=.34, ferne=.0, pan=.0):
    """Wetzstein an der Klinge: abwechselnd Ober- und Unterseite, jeder Zug ein Kratzen, das in ein helles
    „Ting“ ausläuft."""
    out = np.zeros(n); r = rng(seed)
    for z in range(zuege):
        L = r.uniform(.16, .22); m = int((L + 1.0) * SR); tt = np.arange(m) / SR
        side = 1.0 if z % 2 == 0 else 1.035
        scr = core.svf(core.white(m, seed + 10 + z), (4200 + 2600 * tt / L) * side, 3.0) * np.sin(np.pi * np.clip(tt / L, 0, 1)) ** .7
        k0 = int(L * .8 * SR)
        ting = np.zeros(m)
        ting[k0:] = _modes(m - k0, _KLINGE * side, [.45, .6, .4, .2, .12], [.9, .7, .5, .35, .25], seed + 30 + z, att=.001)
        _x = _norm(scr) * .5 + _norm(ting) * .45
        i = int((t + z * abstand + r.normal(0, .02)) * SR)
        if i < n:
            out[i:i + m] += _x[:n - i]
    return raum(core.pan2(out, pan), ferne, seed + 5)


# ------------------------------------------------------------------ Schritte
def gang(t0, t1, schritt=.56, jitter=.03, seed=0, stocken=None):
    """Zeitpunkte von Schritten. stocken=(t_stopp, t_weiter): dazwischen keine Schritte."""
    ts = takt(t0, t1, schritt, jitter / schritt * .56, seed)
    if stocken:
        a, b = stocken
        ts = [t for t in ts if t < a] + takt(b, t1, schritt, jitter / schritt * .56, seed + 1)
    return ts


def _tritt(seed, untergrund, staerke):
    r = rng(seed); n = int(.45 * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for j, (dt, g) in enumerate(((0.0, 1.0), (r.uniform(.07, .11), .6))):   # Ferse, dann Ballen
        i = int(dt * SR); m = n - i; tm = np.arange(m) / SR
        thud = lp(core.white(m, seed + j), 220, 2) * np.exp(-tm / .02) + .22 * np.sin(2 * np.pi * 68 * tm) * np.exp(-tm / .025)
        x[i:] += thud * g * .9 * (.7 + .3 * staerke)
        if untergrund == 'stoppeln':                                  # Halmstümpfe brechen, Stroh raschelt
            cr = np.zeros(m); dur = r.uniform(.07, .16)
            for _ in range(int(r.uniform(60, 110) * g * staerke)):
                p = r.exponential(dur / 3)
                if p >= dur: continue
                k = int(p * SR); L = int(r.uniform(.0004, .0018) * SR)
                cr[k:k + L] += r.standard_normal(L) * r.uniform(.2, 1) * np.exp(-p / dur * 2)
            ru = bp(core.white(m, seed + 5 + j), 900, 4500) * np.exp(-tm / .05) * .25
            x[i:] += _norm(bp(cr, 1300, 7500)) * .8 * g + ru * g
        else:                                                         # Erde: nur Krümel
            x[i:] += bp(core.white(m, seed + 7 + j), 500, 2500) * np.exp(-tm / .025) * .25 * g
    return x * fade(n, 0, .1)


def schritte(n, tritte, seed=31, untergrund='stoppeln', staerke=1.0, pan=.0, ferne=.0):
    """Schritte zu den Zeiten tritte (z. B. gang()). untergrund 'stoppeln' oder 'erde'.
    staerke, pan: Zahl oder Liste pro Schritt (nähern: steigend, vorbeigehen: pan wandert)."""
    out = np.zeros((2, n))
    for i, t in enumerate(np.atleast_1d(tritte)):
        _add(out, core.pan2(_tritt(seed * 17 + i, untergrund, _per(staerke, 0, i)), _per(pan, 0, i)), t, _per(staerke, 0, i))
    return raum(hp(out, 45), ferne, seed + 6, nachhall=.35)


def stroh(n, tritte, seed=32, staerke=1.0, pan=.0):
    """Rascheln einer getragenen Garbe, im Takt der Schritte."""
    t = _t(n); d = np.full(n, 6.0)
    for s in np.atleast_1d(tritte):
        d += 260 * np.exp(-((t - s - .05) / .09) ** 2)
    return gras(n, seed, dichte=d, pan=pan, hell=(700, 4200), staerke=staerke)


# ------------------------------------------------------------------ Knarrendes Holz
_KNARR = {   # Reibrate (Hz) von, bis; Körper (Frequenzpunkte, dB); Metallanteil
    'holz':  ((45, 150), ([60, 120, 250, 500, 900, 1800, 4000, 9000], [-24, -8, 0, -2, -4, -10, -18, -30]), 0.0),
    'bank':  ((16, 70), ([50, 90, 180, 350, 700, 1500, 3500, 8000], [-20, -4, 0, -3, -8, -14, -22, -34]), 0.0),
    'angel': ((170, 430), ([150, 300, 700, 1400, 2800, 5000, 9000, 15000], [-30, -14, -4, 0, -2, -6, -14, -26]), .35),
}


def knarren(n, t, dauer=.9, seed=41, art='holz', staerke=1.0, pan=.0, ferne=.0):
    """Knarren durch Haftreibung: unregelmäßige Impulsfolge, deren Rate gleitet, durch einen Holzkörper.
    art 'holz' (Balken, Tor), 'bank' (tief, ächzend), 'angel' (Türangel, gequietscht, mit Metall)."""
    (r0, r1), (fp, gd), metall = _KNARR[art]
    r = rng(seed); m = int((dauer + .3) * SR)
    rate = r0 + (r1 - r0) * np.clip(np.sin(np.pi * np.clip(np.arange(m) / SR / dauer, 0, 1)) ** r.uniform(.6, 1.4)
                                    * (1 + .35 * slow(m, 3, seed + 1)), 0, 1.2)
    env = np.sin(np.pi * np.clip(np.arange(m) / SR / dauer, 0, 1)) ** .5
    env = env * np.clip(.55 + .6 * slow(m, 11, seed + 4) + .3 * slow(m, 37, seed + 5), .05, 1.2)   # ruckelt
    x = np.zeros(m); ph = 0.0; i = 0
    while i < m:
        ph += rate[i] / SR * (1 + r.normal(0, .07))
        i += max(1, int(SR / max(rate[i], 1) * r.uniform(.88, 1.12)))
        if i < m and r.random() > .05:                                # gelegentlich rutscht es durch
            x[i] += r.uniform(.5, 1) * env[i]
    body = _inst.body_fir(fp, gd, seed + 2, rough=6.0)
    y = core.conv(x, body)[:m]
    if metall:
        y += metall * core.conv(x, _modes(int(.08 * SR), [1180, 2870, 4330, 6100], [1, .7, .4, .2], [.06, .05, .04, .03], seed + 3))[:m]
    y = _norm(y) * fade(m, .01, .08) * staerke
    out = np.zeros((2, n))
    _add(out, core.pan2(y, pan), t)
    return raum(out, ferne, seed + 7)


# ------------------------------------------------------------------ Zither, Motiv „Garbe“
MOTIV_GARBE = [('A4', 0.0, 1.0), ('C5', .62, .85), ('G4', 1.30, 1.0)]   # Ton, Einsatz (s), Stärke
_VERSTIMMT = [17.0, -23.0, 11.0]                                         # Cent je Ton bei verstimmt=1
_ZITHER_KORPUS = ([70, 140, 240, 400, 700, 1400, 3000, 6000, 12000], [-22, -6, 0, -3, 0, -2, -4, -9, -18])
_FREISAITEN = ['D3', 'A3', 'D4', 'F#4']                                  # Begleitsaiten, schwingen mit


def zither_ton(m, staerke=1.0, seed=51, cent=0.0, schwebung=.3, dauer=4.5):
    """Ein gezupfter Ton der Zither: Stahlsaite nah am Steg mit Ring angerissen, zwei Schwingungsebenen
    (leichte Schwebung), Holzkorpus, mitschwingende Freisaiten. -> Mono."""
    r = rng(seed); f0 = float(core.mtof(m)) * 2 ** (cent / 1200)
    B = 1.4e-4; K = int(min(12000 / f0, 48)); k = np.arange(1, K + 1)
    fk = k * f0 * np.sqrt(1 + B * k * k)
    pos = r.uniform(.11, .15); fc = (2600 + 2600 * staerke) * (f0 / 440) ** .2
    a = (np.abs(np.sin(k * np.pi * pos)) + .03) / k ** .95 / (1 + (fk / fc) ** 2) ** .7 * db(r.normal(0, 1.2, K))
    T = 4.2 * (262 / f0) ** .35
    tk = T / (1 + .14 * (k - 1) + (fk / 4200) ** 1.6)
    n = int(dauer * SR)
    x = _modes(n, fk, a, tk, seed, att=.0004, phase=.15)
    x += .5 * _modes(n, fk + schwebung * k ** .5, a * .7, tk * 1.25, seed + 1, att=.0006)    # zweite Ebene
    q = int(.02 * SR)
    x[:q] += hp(core.white(q, seed + 2), 2800) * np.exp(-np.arange(q) / SR / .0015) * .12 * staerke   # Ring
    y = core.conv(x, _inst.body_fir(*_ZITHER_KORPUS, seed=7, rough=4.0))[:n]
    sym = np.zeros(n)                                                 # Freisaiten: nur passende Teiltöne
    for s in _FREISAITEN:
        g0 = float(core.mtof(core.nt(s)))
        for h in range(1, 9):
            fh = g0 * h; near = np.min(np.abs(fk - fh)) / fh
            if near < .012:
                sym += _modes(n, [fh], [.05 / h ** .5], [3.5], seed + 3 + h, att=.03)
    return (y / (np.abs(y).max() + 1e-12) + sym) * staerke * fade(n, 0, .6)


def zither(n, t, seed=52, motiv=None, transponieren=0, verstimmt=0.0, tempo=1.0, pan=-.1, ferne=.0):
    """Motiv „Garbe“ ab Sekunde t. transponieren in Halbtönen (s11: −1); verstimmt 0 (richtig, s42) …
    1 (deutlich unsauber, s06 etwa .6): jeder Ton weicht um feste Cents ab, die Saitenebenen schweben stärker."""
    motiv = motiv or MOTIV_GARBE
    out = np.zeros(n)
    for i, (name, dt, g) in enumerate(motiv):
        x = zither_ton(core.nt(name) + transponieren, g, seed + 10 * i,
                       cent=verstimmt * _VERSTIMMT[i % 3], schwebung=.25 + 2.2 * verstimmt)
        j = int((t + dt / tempo) * SR)
        if j < n:
            out[j:j + len(x)] += x[:n - j]
    st = core.widen(core.pan2(out, pan), seed, .25)
    return raum(st, ferne, seed + 8, nachhall=.8)
