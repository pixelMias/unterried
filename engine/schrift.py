"""Gezeichnete Schrift für Texttafeln und Titel (Bibel: keine Schriften außer selbst gezeichneten).

Jeder Buchstabe ist ein Skelett aus wenigen Federzügen in Font-Einheiten (Grundlinie 0, x-Höhe 50,
Versalhöhe 70, Oberlänge 74, Unterlänge −22, y nach oben). Gezeichnet wird wie mit einer Breitfeder:
Die Strichbreite hängt vom Winkel zwischen Zug und Feder ab (dick bei Abstrichen, dünn bei Haarstrichen).
Jeder Buchstabe einer Zeile ist etwas anders gesetzt (Lage, Drehung, Größe, fest pro Position), und die
Zeichnung zittert auf Dreiern (boil). Die Farbe sitzt als trockene Gouache auf dem Papier: Kanten
ausgefranst, an dünnen Stellen bricht der Strich auf.

    from engine import schrift
    a = schrift.maske(['In Unterried, the last corner', 'of every field is left standing.'],
                      cx=960, cy=500, xh=34, f=f // 3)          # Deckung 0..1, (H, W)
    img = schrift.auftragen(papier, a, '#c9cfdc', seed=3)
"""
import math
import numpy as np, cv2, cairo
from . import W, H
from .paint import rgb, fbm, f32
from .ink import Cel, spl, resample, ribbon, boil

XH = 50.0                                  # x-Höhe in Font-Einheiten

# ---------------------------------------------------------------- Skelette
# Buchstabe -> (Vorschub, [Zug, ...]); ein Zug ist eine Liste von Punkten, durch die ein Spline läuft.
# Ecken sind Zuganfänge: Wo die Feder absetzt, beginnt ein neuer Zug.
_G = {
    'a': (38, [[(7, 40), (15, 49), (26, 49), (31, 40), (31, 6), (35, 0)],
               [(31, 28), (16, 25), (7, 16), (9, 4), (19, 0), (31, 10)]]),
    'b': (40, [[(7, 74), (7, 0)], [(7, 30), (16, 46), (28, 48), (35, 30), (34, 12), (25, 1), (14, 1), (7, 8)]]),
    'c': (34, [[(31, 41), (24, 49), (13, 47), (5, 32), (5, 16), (12, 3), (23, 0), (31, 7)]]),
    'd': (40, [[(33, 74), (33, 4), (37, 0)], [(33, 36), (25, 48), (13, 47), (5, 32), (6, 12), (14, 1), (25, 2), (33, 14)]]),
    'e': (36, [[(6, 26), (31, 26), (30, 40), (22, 49), (12, 47), (5, 33), (5, 16), (12, 3), (23, 0), (31, 8)]]),
    'f': (21, [[(25, 70), (19, 75), (13, 72), (10, 62), (10, 0)], [(2, 48), (20, 48)]]),
    'g': (38, [[(31, 31), (26, 46), (16, 49), (7, 40), (7, 22), (16, 13), (26, 16), (31, 31)],
               [(31, 49), (31, -8), (25, -20), (14, -22), (5, -14)]]),
    'h': (40, [[(7, 74), (7, 0)], [(7, 32), (16, 47), (27, 48), (33, 38), (33, 0)]]),
    'i': (16, [[(8, 49), (8, 0)], [(5.5, 67.5), (10.0, 59.5)]]),
    'j': (16, [[(9, 49), (9, -12), (4, -21), (-2, -20)], [(6.5, 67.5), (11.0, 59.5)]]),
    'k': (36, [[(7, 74), (7, 0)], [(30, 49), (8, 22)], [(14, 28), (32, 0)]]),
    'l': (16, [[(8, 74), (8, 4), (12, 0)]]),
    'm': (58, [[(7, 49), (7, 0)], [(7, 34), (14, 47), (23, 48), (29, 38), (29, 0)],
               [(29, 36), (36, 47), (45, 48), (51, 38), (51, 0)]]),
    'n': (40, [[(7, 49), (7, 0)], [(7, 32), (16, 47), (27, 48), (33, 38), (33, 0)]]),
    'o': (40, [[(20, 49), (8, 43), (4, 25), (9, 6), (20, 0), (31, 6), (36, 25), (32, 43), (20, 49)]]),
    'p': (40, [[(7, 49), (7, -22)], [(7, 30), (16, 46), (28, 48), (35, 30), (34, 12), (25, 1), (14, 1), (7, 8)]]),
    'q': (40, [[(33, 49), (33, -22)], [(33, 36), (25, 48), (13, 47), (5, 32), (6, 12), (14, 1), (25, 2), (33, 14)]]),
    'r': (27, [[(7, 49), (7, 0)], [(7, 33), (13, 45), (20, 49), (25, 47)]]),
    's': (32, [[(27, 43), (20, 49), (10, 47), (6, 38), (10, 30), (22, 22), (27, 13), (23, 3), (12, 0), (4, 7)]]),
    't': (22, [[(10, 64), (10, 8), (14, 1), (20, 3)], [(2, 48), (19, 48)]]),
    'u': (40, [[(7, 49), (7, 12), (13, 1), (24, 1), (33, 14)], [(33, 49), (33, 4), (37, 0)]]),
    'v': (36, [[(3, 49), (18, 0)], [(18, 0), (33, 49)]]),
    'w': (52, [[(3, 49), (14, 0)], [(14, 0), (26, 38)], [(26, 38), (38, 0)], [(38, 0), (49, 49)]]),
    'x': (34, [[(4, 49), (30, 0)], [(30, 49), (4, 0)]]),
    'y': (36, [[(3, 49), (18, 4)], [(33, 49), (16, -12), (9, -21), (2, -20)]]),
    'z': (34, [[(5, 48), (29, 48)], [(29, 48), (5, 0)], [(5, 0), (30, 0)]]),
    'A': (50, [[(4, 0), (25, 70)], [(25, 70), (46, 0)], [(12, 24), (38, 24)]]),
    'B': (44, [[(7, 70), (7, 0)], [(7, 70), (28, 70), (36, 62), (36, 46), (28, 38), (7, 38)],
               [(7, 38), (31, 38), (40, 29), (40, 9), (31, 0), (7, 0)]]),
    'C': (48, [[(43, 58), (34, 69), (22, 70), (10, 62), (5, 45), (5, 25), (11, 8), (23, 0), (35, 1), (44, 10)]]),
    'D': (50, [[(7, 70), (7, 0)], [(7, 70), (26, 70), (40, 60), (45, 38), (43, 18), (31, 3), (7, 0)]]),
    'E': (40, [[(7, 70), (7, 0)], [(7, 70), (36, 70)], [(7, 37), (30, 37)], [(7, 0), (37, 0)]]),
    'F': (38, [[(7, 70), (7, 0)], [(7, 70), (35, 70)], [(7, 37), (29, 37)]]),
    'G': (52, [[(44, 58), (35, 69), (23, 70), (10, 62), (5, 45), (5, 25), (11, 8), (23, 0), (36, 2), (45, 10), (45, 30)],
               [(30, 30), (46, 30)]]),
    'H': (50, [[(7, 70), (7, 0)], [(43, 70), (43, 0)], [(7, 37), (43, 37)]]),
    'I': (24, [[(12, 70), (12, 0)], [(5, 70), (19, 70)], [(5, 0), (19, 0)]]),
    'J': (28, [[(21, 70), (21, 10), (15, 1), (6, 1), (1, 8)]]),
    'K': (44, [[(7, 70), (7, 0)], [(39, 70), (8, 30)], [(17, 39), (41, 0)]]),
    'L': (38, [[(7, 70), (7, 0)], [(7, 0), (35, 0)]]),
    'M': (60, [[(6, 0), (9, 70)], [(9, 70), (30, 12)], [(30, 12), (51, 70)], [(51, 70), (54, 0)]]),
    'N': (50, [[(7, 0), (7, 70)], [(7, 70), (43, 0)], [(43, 0), (43, 70)]]),
    'O': (54, [[(27, 70), (11, 62), (4, 36), (10, 9), (27, 0), (44, 9), (50, 36), (43, 62), (27, 70)]]),
    'P': (42, [[(7, 70), (7, 0)], [(7, 70), (29, 70), (38, 61), (38, 43), (29, 34), (7, 34)]]),
    'Q': (54, [[(27, 70), (11, 62), (4, 36), (10, 9), (27, 0), (44, 9), (50, 36), (43, 62), (27, 70)], [(30, 10), (46, -10)]]),
    'R': (44, [[(7, 70), (7, 0)], [(7, 70), (29, 70), (38, 61), (38, 43), (29, 34), (7, 34)], [(22, 34), (41, 0)]]),
    'S': (40, [[(36, 60), (28, 69), (16, 70), (7, 62), (7, 49), (15, 40), (29, 32), (36, 22), (35, 9), (25, 0), (12, 0), (4, 9)]]),
    'T': (44, [[(22, 70), (22, 0)], [(3, 70), (41, 70)]]),
    'U': (50, [[(7, 70), (7, 22), (13, 5), (25, 0), (37, 5), (43, 22), (43, 70)]]),
    'V': (48, [[(3, 70), (24, 0)], [(24, 0), (45, 70)]]),
    'W': (66, [[(3, 70), (17, 0)], [(17, 0), (33, 55)], [(33, 55), (49, 0)], [(49, 0), (63, 70)]]),
    'X': (46, [[(5, 70), (41, 0)], [(41, 70), (5, 0)]]),
    'Y': (44, [[(3, 70), (22, 36)], [(41, 70), (22, 36)], [(22, 36), (22, 0)]]),
    'Z': (44, [[(5, 70), (39, 70)], [(39, 70), (5, 0)], [(5, 0), (40, 0)]]),
    ',': (14, [[(7, 5), (8, 0), (4, -10)]]),
    '.': (16, [[(4.5, 9.0), (9.5, 0.5)]]),
    "'": (12, [[(6, 72), (5, 58)]]),
    '-': (26, [[(4, 24), (22, 24)]]),
    ' ': (15, []),
}
_PUNKT = {',', '.', "'"}                   # kurze Züge: breit und ohne Verjüngung (Tupfer)
_KERN = {('m', '.'): 7, ('n', '.'): 6, ('h', '.'): 6, ('i', '.'): 5, ('l', '.'): 4, ('d', '.'): 2,
         ('t', 'a'): -2, ('t', 'o'): -2, ('t', 'e'): -2, ('f', 'o'): -3, ('f', 'e'): -2, ('f', 'a'): -2,
         ('r', 'n'): 1, ('r', 'i'): 1, ('r', 'y'): -3, ('r', ' '): -3, ('f', ' '): -3, ('T', 'H'): 2, ('L', 'A'): -4, ('A', 'S'): -2, ('y', '.'): -4,
         ('t', 'h'): -1, ('f', 'i'): -1, ('e', ','): -2, ('d', ','): -2,
         ('g', '.'): 2, ('r', 'r'): 2, ('r', 'i'): 0}
NIB = math.radians(32)                    # Federwinkel gegen die Waagrechte


def breite(text, versalien=False, sperren=None):
    """Breite einer Zeile in Font-Einheiten."""
    sperren = SPERREN if sperren is None else sperren
    w = 0.0
    for i, ch in enumerate(text):
        w += _G.get(ch, _G[' '])[0] * BREIT + sperren + (_KERN.get((ch, text[i + 1]), 0) if i + 1 < len(text) else 0)
    return w - sperren


BREIT = 1.07                              # Buchstaben etwas breiter als die Skelette
SPERREN = 2.5                             # Grundabstand zwischen Buchstaben, Font-Einheiten


def _rand(cel_d, quads, cols):
    for q, c in zip(quads, cols):
        cel_d.fill(q, c)


def federzug(cel, cel_d, P, nib_px, seed=0, zittern=.25, dicke=.13):
    """Breitfeder: das Plättchen (Länge nib_px, Winkel NIB) wird den Pfad entlang gezogen. Die Fläche
    ist die Vereinigung der Vierecke zwischen aufeinanderfolgenden Plättchenlagen; dazu eine dünne Spur
    (dicke · nib) für die Haarstriche. In cel_d (optional) landen pro Viereck Fortschritt entlang des
    Zugs (R) und Zugrichtung (G, B als cos/sin des doppelten Winkels) für den Farbauftrag."""
    from .ink import noise1
    P = resample(P, 1.2)
    n = len(P)
    if n < 2:
        return
    r = np.random.default_rng(abs(int(seed)))
    T = np.gradient(P, axis=0) if n > 2 else np.repeat(P[1:] - P[:1], 2, 0)
    T /= np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9
    Nn = np.c_[-T[:, 1], T[:, 0]]
    P = P + Nn * (noise1(n, 18, r) * zittern)[:, None]               # die Hand zittert
    L = nib_px * (1 + .08 * noise1(n, 30, r))                         # Druck: Feder spreizt etwas
    L[:max(1, n // 12)] *= .92                                         # Ansatz
    v = np.c_[np.full(n, math.cos(NIB)), np.full(n, -math.sin(NIB))] * (L / 2)[:, None]
    A, B = P - v, P + v
    quads, cols = [], []
    for i in range(n - 1):
        q = np.array([A[i], B[i], B[i + 1], A[i + 1]])
        ar = .5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
        if abs(ar) < 1e-6:
            continue
        quads.append(q if ar > 0 else q[::-1])
        if cel_d is not None:
            d = P[i + 1] - P[i]; ph = 2 * math.atan2(d[1], d[0])
            cols.append((i / (n - 1), .5 + .5 * math.cos(ph), .5 + .5 * math.sin(ph)))
    if quads:
        cel.fill(quads, '#ffffff')
        # Plättchen an Anfang und Ende: schräg abgeschnittene Enden
        cel.fill([np.array([A[0], B[0], B[0] + T[0] * .8, A[0] + T[0] * .8]),
                  np.array([A[-1], B[-1], B[-1] - T[-1] * .8, A[-1] - T[-1] * .8])], '#ffffff')
    cel.line(P, w=max(1.1, dicke * nib_px), col='#ffffff', taper=(0, 0), press=.1, seed=seed, tremor=0)
    if cel_d is not None and quads:
        _rand(cel_d, quads, cols)


def _ansaetze(ch, Z):
    """Kleine Federansätze: Schaft von oben bekommt links einen Anstrich, Schaft auf der Grundlinie einen
    kurzen Ausstrich nach rechts (nur Kleinbuchstaben, nur senkrechte Züge)."""
    if not ch.islower() or len(Z) < 2 or ch in 'ijsoce':
        return Z
    x0, y0 = Z[0]; x1, y1 = Z[1]
    senk_ab = abs(x1 - x0) < 1.5 and y1 < y0 - 20
    if senk_ab and y0 >= 47:
        Z = np.vstack([[x0 - 4.5, y0 - 5.5], Z])
    xe, ye = Z[-1]; xp, yp = Z[-2]
    if abs(xe - xp) < 1.5 and yp > ye + 20 and abs(ye) < 1:
        Z = np.vstack([Z[:-1], [xe, ye + 2.5], [xe + 4.5, ye]])
    return Z


def zeile(cel, text, x0, y0, xh, seed=0, f=0, boil_px=.55, nib=.21, sperren=SPERREN, cel_d=None):
    """Eine Zeile ab (x0, Grundlinie y0) in ein Cel zeichnen. xh: x-Höhe in px; nib: Federbreite / x-Höhe;
    f: Zeichnungsnummer (Zittern), z. B. f // 3. cel_d: optionales Cel für Strichdaten (siehe federzug)."""
    s = xh / XH
    nib_px = nib * xh
    x = x0
    wander = np.random.default_rng(seed + 77)
    wellen = wander.normal(0, .035 * xh, 4)                          # Grundlinie wandert sacht über die Zeile
    for i, ch in enumerate(text):
        adv, zuege = _G.get(ch, _G[' '])
        r = np.random.default_rng(seed * 1000 + i)                # fest pro Position: so ist dieser Buchstabe gesetzt
        rot = r.normal(0, .014)
        dy = r.normal(0, .03 * xh) + wellen[0] * math.sin(i * .19 + wellen[1]) + wellen[2] * math.sin(i * .07 + wellen[3])
        sc = s * (1 + r.normal(0, .028))
        c, sn = math.cos(rot), math.sin(rot)
        for k, Z in enumerate(zuege):
            Z = _ansaetze(ch, np.asarray(Z, float))
            p = np.c_[x + (Z[:, 0] * BREIT * c - Z[:, 1] * sn) * sc, y0 + dy - (Z[:, 0] * BREIT * sn + Z[:, 1] * c) * sc]
            p = boil(p, boil_px, seed * 7919 + i * 31 + k * 7 + f * 104729)
            q = spl(p, n=8) if len(p) > 2 else resample(p, 1.2)
            federzug(cel, cel_d, q, nib_px * (1.12 if ch in _PUNKT or len(Z) == 2 and np.hypot(*(Z[1] - Z[0])) < 8 else 1),
                     seed=seed + i * 13 + k + f * 3)
        x += (adv * BREIT + sperren + (_KERN.get((ch, text[i + 1]), 0) if i + 1 < len(text) else 0)) * sc
    return x


def maske(zeilen, cx, cy, xh, f=0, seed=1, zeilenabstand=2.2, nib=.21, sperren=None, versalien=False, daten=False):
    """Mehrere Zeilen mittig um (cx, cy) setzen -> Deckung (H, W) float 0..1. Die Zeilen sind mittig
    ausgerichtet; cy ist die Mitte des Blocks (zwischen x-Höhe der ersten und Grundlinie der letzten Zeile)."""
    s = xh / XH
    sperren = SPERREN if sperren is None else sperren
    h_blk = (len(zeilen) - 1) * zeilenabstand * xh
    top = cy - h_blk / 2 + (xh if not versalien else xh * 70 / 50) / 2
    cel = Cel(W, H, 0, 0)
    cel_d = Cel(W, H, 0, 0, ss=1) if daten else None
    if cel_d is not None:
        cel_d.ctx.set_antialias(cairo.ANTIALIAS_NONE)
    for j, t in enumerate(zeilen):
        w = breite(t, sperren=sperren) * s
        zeile(cel, t, cx - w / 2, top + j * zeilenabstand * xh, xh, seed=seed + 101 * j, f=f, nib=nib, sperren=sperren, cel_d=cel_d)
    a = cel.rgba()[..., 3]
    if not daten:
        return a
    d = cel_d.rgba()
    return a, np.clip(d[..., :3] / np.maximum(d[..., 3:4], 1e-4), 0, 1)


def _schleif(h, w, seed, winkel=6):
    """Schleifspuren: gestrecktes Rauschen in `winkel` Richtungen (0 … 180°). -> (winkel, h, w)"""
    out = []
    for k in range(winkel):
        a = 180.0 * k / winkel
        m = int(math.hypot(h, w)) + 4
        nz = fbm(m, m, (1.3, 3.0), (1, .5), seed + k, aspect=6.0)
        M = cv2.getRotationMatrix2D((m / 2, m / 2), -a, 1.0)
        rot = cv2.warpAffine(nz, M, (m, m), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        y0, x0 = (m - h) // 2, (m - w) // 2
        out.append(rot[y0:y0 + h, x0:x0 + w])
    return np.stack(out)


def auftragen(papier, deckung, farbe, seed=3, trocken=.3, dichte=.82, daten=None):
    """Deckung als trockene Gouache aufs Papier. Mit daten (aus maske(..., daten=True)): am Zuganfang
    satte Farbe, gegen das Ende geht sie aus und bricht in Schleifspuren auf, die der Zugrichtung folgen.
    Die Füllung nimmt den Papierzahn an. papier float (H, W, 3). Gerechnet wird nur im Kasten um die Schrift."""
    from .paint import warp_by
    out = papier.copy()
    ys, xs = np.nonzero(deckung > .01)
    if len(xs) == 0:
        return out
    y0, y1 = max(0, ys.min() - 8), min(H, ys.max() + 9)
    x0, x1 = max(0, xs.min() - 8), min(W, xs.max() + 9)
    h, w = y1 - y0, x1 - x0
    a = np.clip(deckung[y0:y1, x0:x1], 0, 1).astype(f32)
    a = warp_by(a, .25, 5.0, seed + 5)
    rr = np.random.default_rng(seed)
    korn = fbm(h, w, (2.2, 1.1), (1, .6), seed)
    if daten is not None:
        d = daten[y0:y1, x0:x1]
        t = d[..., 0]
        ang = (np.arctan2(d[..., 2] * 2 - 1, d[..., 1] * 2 - 1) % (2 * np.pi)) / (2 * np.pi)   # 0..1 = 0..180°
        S = _schleif(h, w, seed + 20)
        kf = ang * len(S); k0 = np.floor(kf).astype(int) % len(S); k1 = (k0 + 1) % len(S); u = kf - np.floor(kf)
        ii, jj = np.indices((h, w))
        schleif = S[k0, ii, jj] * (1 - u) + S[k1, ii, jj] * u
        ladung = 1 - .65 * np.clip((t - .35) / .65, 0, 1) ** 1.3                # Farbe geht aus
    else:
        schleif = fbm(h, w, (14, 5), (1, .5), seed + 1, aspect=3.0); ladung = np.ones_like(a)
    g = .5 + .5 * np.clip(.55 * korn + .45 * schleif, -1, 1)
    thr = trocken * (1 - a) ** .8 + (1 - ladung) * .55
    aa = np.clip((a * 1.15 - thr - (1 - g) * (.18 + .55 * (1 - ladung))) / .35, 0, 1) * a ** .5
    aa = cv2.GaussianBlur(aa, (0, 0), .55) * dichte * (.86 + .14 * ladung)
    flk = 1 + .08 * fbm(h, w, (60, 22), (1, .5), seed + 2) + .08 * korn * .8
    col = rgb(farbe)[None, None, :] * flk[..., None]
    out[y0:y1, x0:x1] = papier[y0:y1, x0:x1] * (1 - aa[..., None]) + col * aa[..., None]
    return out


def papier(grund='#17141a', seed=7):
    """Dunkles Papier: große Flecken, Faser, ein Hauch Wärme in der Mitte. -> float (H, W, 3)."""
    from .paint import tooth, mottle
    base = np.ones((H, W, 3), f32) * rgb(grund)
    gross = fbm(H, W, (420, 160, 60), (1, .55, .3), seed)
    img = base * (1 + .10 * gross[..., None])
    img = mottle(img, .05, seed + 1, hue=.002, scales=(90, 30, 11))
    img *= tooth(H, W, seed + 2, .06)
    faser = fbm(H, W, (30, 9), (1, .5), seed + 3, aspect=6.0)
    img *= 1 + .025 * faser[..., None]
    return img.astype(f32)
