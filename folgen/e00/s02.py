"""Standbild „Feld bei Nacht“, neu gemalt mit engine.paint (CLAUDE.md, nächster Schritt 1).

Komposition aus prototypes/still.py: Laterne am Pfahl links, die Gestalt am Feldrand, eine Vogelscheuche
rechts, Mond rechts oben, Waldrand am Horizont, ein ausgetretener Weg. Alles in Metern gesetzt
(Kamera 1,6 m hoch, Brennweite 1500 px), damit Größen stimmen: Gestalt 2,8 m, Vogelscheuche 2,0 m.

Malreihenfolge: Wertmassen (Führungsbild) -> Pinselstriche nach Form (Himmel waagrecht, Feld senkrecht)
-> Halme in Tiefenreihenfolge, die Cels an ihrer Tiefe dazwischen -> Nebel in waagrechten Bändern
-> Pigment und Papier. Pro Frame kommt nur das Licht dazu (Laterne flackert auf Zweiern).

Die Gestalt hier ist ein Platzhalter-Cel, bis engine/gestalt.py existiert (Schritt 2).
"""
import hashlib, math
import numpy as np, cv2
from tools.shot import Shot as Base, plate, W, H
from engine import paint as P
from engine.paint import rgb, f32, fbm, smooth, Canvas, arcs, jit_color
from engine.ink import Cel, spl, boil

VER = hashlib.md5(open(__file__, 'rb').read()).hexdigest()[:8]   # Platten neu, sobald sich der Code ändert

# ------------------------------------------------------------------ Kamera und Welt
F = 1500.0                  # Brennweite px
EYE = 1.6                   # Augenhöhe m
YH = 600.0                  # Horizont (px)
CX = W / 2


def depth(y):
    """Bodenabstand (m) für Bildzeile y unterhalb des Horizonts."""
    return EYE * F / np.maximum(np.asarray(y, f32) - YH, 1e-3)


def foot_y(d):
    return YH + EYE * F / d


def world_x(x, d):
    return (np.asarray(x, f32) - CX) * d / F


POST = dict(x=560.0, d=9.7)                    # Laternenpfahl
FIG = dict(x=1092.0, d=31.0)                   # die Gestalt, im Nebelband
SCARE = dict(x=1490.0, d=27.0)                 # Vogelscheuche
for o in (POST, FIG, SCARE):
    o['y'] = foot_y(o['d']); o['s'] = F / o['d']          # Fußpunkt und px pro Meter
LANT_H = 1.52                                   # Höhe der Laternenmitte (m)
LANT = (POST['x'] + 0.36 * POST['s'], POST['y'] - LANT_H * POST['s'])   # Laterne im Bild (px)
LW = (world_x(LANT[0], POST['d']), POST['d'], LANT_H)                    # Laterne in der Welt (m)
MOON = (1455.0, 196.0, 33.0)

# Farbskript Nacht (Bibel)
SKY0, SKY1 = rgb('#0a0d16'), rgb('#1c2230')
CLOUD_D, CLOUD_L = rgb('#3a4050'), rgb('#6f7686')
FIELD_L, FIELD_D = rgb('#3b3424'), rgb('#1f1c14')
TREE = rgb('#0e1116')
FOG = rgb('#363b45')
MOONC = rgb('#c9cfdc')
LANTC, CORE = rgb('#ffb458'), rgb('#fff0c8')
SHADOW = rgb('#141826')
FIGC = rgb('#0d0c12')
WOOD_L, WOOD_D = rgb('#4a3a30'), rgb('#2a2128')

GY, GX = np.mgrid[0:H, 0:W].astype(f32)


def path_geom(tg):
    """Mitte und halbe Breite des Wegs (px) für Feldtiefe tg (0 Horizont .. 1 Bildunterkante): breiter nach vorn, geschwungen."""
    tg = np.asarray(tg, f32)
    return 985 + 330 * tg ** 1.8 + 70 * np.sin(tg * 2.6) * tg, 5 + 240 * tg ** 1.25


def lantern_ground():
    """Beleuchtungsstärke der Laterne auf dem Boden (kurzer Abfall), aus echter 3D-Entfernung."""
    d = depth(GY)
    xw = world_x(GX, d)
    r2 = (xw - LW[0]) ** 2 + (d - LW[1]) ** 2 + LW[2] ** 2
    I = 1.0 / (1 + r2 / 2.2 ** 2)
    return np.where(GY > YH + 1, I, 0).astype(f32)


def fog_density(y):
    """Nebel in zwei Bändern: dicht am Horizont, dünn über dem Feld."""
    y = np.asarray(y, f32)
    return (0.55 * np.exp(-((y - (YH + 4)) / np.where(y < YH, 22, 38)) ** 2) + 0.16 * np.exp(-((y - 705) / 60) ** 2)).astype(f32)


def fog_field():
    """2D-Nebel: drei Schichten mit Luft dazwischen, wellige Oberkanten, in x unterbrochen."""
    fx = lambda sc, sd: fbm(1, W, (sc, sc * .35), (1, .4), sd)[0][None, :]
    out = np.zeros((H, W), f32)
    for yc, sig, amp, sd in ((YH - 22, 20, .42, 61), (YH + 6, 26, .55, 62), (YH + 40, 20, .32, 63), (705, 55, .14, 64)):
        yy = GY - (yc + 9 * fx(160, sd))
        band = np.exp(-(yy / np.where(yy < 0, sig * .7, sig)) ** 2)
        gaps = smooth(-.6, .5, fx(260, sd + 10))
        out += amp * band * gaps
    return np.clip(out, 0, .85).astype(f32)


def fog_scatter():
    """Laternenlicht im Nebel als Hof (Bildraum)."""
    d = np.hypot(GX - LANT[0], (GY - LANT[1]) * 1.25)
    return (0.75 * np.exp(-d / 150) + 0.25 * np.exp(-d / 420)).astype(f32)


# ------------------------------------------------------------------ 1 Wertmassen
def treeline(seed=3):
    """Oberkante des Waldrands (px) pro Spalte: zwei Reihen, die hintere im Nebel heller."""
    r = np.random.default_rng(seed)
    xs = np.arange(W, dtype=f32)
    rows = []
    for row, (base, hmin, hmax, n) in enumerate(((16, 14, 50, 230), (8, 16, 78, 200))):
        top = base + 14 * fbm(1, W, (300, 90, 30), (1, .45, .2), seed + row)[0]
        for _ in range(n):
            xc = r.uniform(-60, W + 60); h = r.uniform(hmin, hmax) * r.uniform(.7, 1.15)
            if r.random() < .3:      # Fichte: spitz, leicht schief
                w = h * r.uniform(.22, .34); lean = r.normal(0, .08)
                prof = h * np.clip(1 - np.abs(xs - xc - lean * (xs - xc)) / w, 0, 1) ** 1.05
            else:                    # Laubbaum: rund und ungleichmäßig
                w = h * r.uniform(.45, .7)
                u = np.clip(1 - ((xs - xc) / w) ** 2, 0, 1)
                prof = h * .85 * np.sqrt(u) * (1 + .12 * np.sin(xs * r.uniform(.15, .35) + r.uniform(0, 6)))
            top = np.maximum(top, prof)
        rows.append(YH + 6 - top)
    return rows                                   # [hinten, vorn]


def guide_and_labels():
    y = GY
    # Himmel: Verlauf, Wolkenmassen in waagrechten Bändern, Licht vom Mond
    t = np.clip(y / YH, 0, 1) ** 1.4
    sky = SKY0 * (1 - t[..., None]) + SKY1 * t[..., None]
    cl = fbm(H, W, (260, 110, 46), (1, .5, .22), 11, aspect=3.2)
    cl += .45 * np.exp(-((y - 230) / 120) ** 2) - .55
    cov = smooth(.0, .6, cl)
    dm = np.hypot(GX - MOON[0], (y - MOON[1]) * 1.4)
    near = np.exp(-dm / 260)[..., None]
    edge = smooth(.1, .45, cl) * (1 - smooth(.45, .95, cl))           # Wolkenkanten fangen das Mondlicht
    cloud = CLOUD_D * (.42 + .10 * smooth(.3, 1.2, cl))[..., None] + CLOUD_L * (near ** 1.5 * (.25 + .4 * edge[..., None])) * .7
    sky = sky * (1 - .8 * cov[..., None]) + cloud * (.8 * cov[..., None])
    sky += MOONC * (.20 * np.exp(-dm / 110) + .08 * np.exp(-dm / 360))[..., None] * (1 - .45 * cov[..., None])
    # Mond: unregelmäßiger Rand, unten von einem Wolkenband angeschnitten
    ang = np.arctan2(y - MOON[1], GX - MOON[0])
    rr = MOON[2] * (1 + .008 * np.sin(5 * ang + .7) + .006 * np.sin(13 * ang + 2.1))
    md = smooth(rr + 2.4, rr - 1.4, np.hypot(GX - MOON[0], y - MOON[1]))
    shade = 1 - .08 * smooth(-.2, 1, (GX - MOON[0]) / MOON[2]) + .03 * fbm(H, W, (9, 4), (1, .5), 77)
    sky = sky * (1 - md[..., None]) + MOONC * (.92 * shade * md)[..., None]

    # Feld: Mondlicht von rechts oben, Vordergrund dunkler, Weg heller
    d = depth(np.maximum(y, YH + 1))
    tg = np.clip((y - YH) / (H - YH), 0, 1)
    tex = fbm(H, W, (60, 22), (1, .5), 21, aspect=.25)
    field = FIELD_L * (1 - tg[..., None]) * .8 + FIELD_D * tg[..., None] * .75
    field *= (1 + .12 * tex)[..., None]
    field *= (1 - .45 * smooth(.6, 1.0, tg) * smooth(.2, 1.0, np.abs(GX - CX) / CX))[..., None]   # dunkle Ecken
    pc, pw = path_geom(tg)                                          # Weg: ausgetretene Erde, kühl
    edge_n = .28 * fbm(H, W, (26, 9), (1, .6), 23)
    path = smooth(1.0, .7, np.abs(GX - pc) / np.maximum(pw, 1) + edge_n) * smooth(0, .04, tg)
    rim_ = smooth(.25, .6, path) * (1 - smooth(.7, 1, path))
    earth = (FIELD_L * .85 + CLOUD_D * .25 + rgb('#2c2e36') * .5 * rim_[..., None]) * (1 + .15 * tex)[..., None] * (1 - .4 * smooth(.3, 1, tg))[..., None]
    field = field * (1 - .85 * path[..., None]) + earth * (.85 * path[..., None])
    Ig = lantern_ground()
    field = field * (.75 + .25 * smooth(.0, .3, tg))[..., None] + field * LANTC * (2.4 * Ig)[..., None]
    field = field * (1 - .25 * smooth(.3, 1, tg)[..., None]) + SHADOW * (.25 * smooth(.3, 1, tg)[..., None])

    # Waldrand: zwei Reihen
    back, front = treeline()
    lab = np.zeros((H, W), np.int32)                               # 0 Himmel, 1 Wald, 2 Feld, 3 Mond
    img = sky.copy()
    m_back = (y >= back[None]) & (y < YH + 8)
    img[m_back] = (TREE * .45 + FOG * .55)[None]
    m_front = (y >= front[None]) & (y < YH + 8)
    img[m_front] = (TREE * .8 + FOG * .2)[None]
    lab[m_back | m_front] = 1
    g = y >= YH + 8
    img[g] = field[g]
    lab[g] = 2
    lab[md > .5] = 3
    lab[g & (path > .5)] = 4

    # Nebel: Bänder, vom Laternenschein gewärmt, in der Ferne höher
    fn = .7 + .6 * (fbm(H, W, (180, 60), (1, .45), 31, aspect=4.0) * .5 + .5)
    Fd = np.clip(fog_field() * fn, 0, .8)[..., None]
    fogc = FOG + LANTC * (.55 * fog_scatter())[..., None]
    img = img * (1 - Fd) + fogc * Fd
    return img.astype(f32), lab


def angle_map(lab):
    """Strichrichtung: Himmel und Nebel waagrecht, Feld und Wald senkrecht, dazwischen fließend."""
    fogw = smooth(.18, .5, fog_density(GY))
    a = np.where(lab == 2, np.pi / 2, 0.0).astype(f32)
    a = np.where(lab == 1, np.pi / 2, a)
    tg = np.clip((GY - YH) / (H - YH), 0, 1)
    dpc = (path_geom(np.minimum(tg + .01, 1))[0] - path_geom(tg)[0]) / (.01 * (H - YH))
    a = np.where(lab == 4, np.arctan2(1.0, dpc), a)                # entlang des Wegs
    a = np.where(lab == 4, a, a * (1 - fogw))
    a += fbm(H, W, (200, 80), (1, .5), 5) * .06
    return a.astype(f32)


# ------------------------------------------------------------------ 3 Cels
def fogmix(col, d, y):
    """Farbe einer Figur in Tiefe d, an Bildhöhe y, in den Nebel gemischt."""
    k = float(np.clip(fog_density(y) * .9 + (1 - math.exp(-d / 90)) * .5, 0, .85))
    return np.asarray(col, f32) * (1 - k) + FOG * k


def lantern_on(px, py, d):
    """Anteil Laternenlicht an einem Weltpunkt (px, py im Bild, Tiefe d)."""
    xw = world_x(px, d); h = (POST['y'] - py) / POST['s'] if d == POST['d'] else 1.0
    r2 = (xw - LW[0]) ** 2 + (d - LW[1]) ** 2 + (h - LW[2]) ** 2
    return 1.0 / (1 + r2 / 2.2 ** 2)


def cel_post():
    o = POST; s = o['s']; x, y = o['x'], o['y']
    top = y - 2.05 * s
    c = Cel(int(1.4 * s), int(2.3 * s), int(x - .5 * s), int(top - .15 * s))
    r = np.random.default_rng(10)
    ink = rgb('#17141a')
    # krummes, nach oben verjüngtes Holz
    vs = np.linspace(0, 1, 7)
    bend = .012 * s * np.sin(vs * 2.6 + .4) + r.normal(0, .6, vs.size)
    half = (.06 - .018 * vs) * s
    yy = y + 2 - vs * (y + 2 - top)
    left = spl(np.c_[x + bend - half, yy]); right = spl(np.c_[x + bend + half, yy])
    c.fill(np.vstack([left, right[::-1]]), WOOD_D * .75)
    c.shade(np.vstack([left, (left * .6 + right * .4)[::-1]]), SHADOW * .9 + WOOD_D * .2)          # kühle Schattenseite
    # Laternenseite: Licht nimmt mit dem Abstand zur Laterne ab
    for i in range(len(vs) - 1):
        v0, v1 = vs[i], vs[i + 1]
        hgt = (v0 + v1) / 2 * 2.05
        k = 1 / (1 + ((hgt - LANT_H) / .5) ** 2)
        seg = lambda P, v: P[int(v * (len(P) - 1))]
        q = [seg(left * .35 + right * .65, v0), seg(right, v0), seg(right, v1), seg(left * .35 + right * .65, v1)]
        c.fill(q, WOOD_D * .8 + WOOD_L * LANTC * 1.5 * k, alpha=.9)
    c.line(left, w=2.0, col=ink, taper=(.05, .2), seed=12, tremor=.6, press=.45)
    c.line(right, w=1.5, col=ink, taper=(.2, .1), seed=13, tremor=.6, press=.45)
    # Arm: Unterseite vom Laternenlicht getroffen
    ay = top + .07 * s
    arm = spl([(x - .01 * s, ay + 1), (x + .18 * s, ay - 1.5), (LANT[0] + .07 * s, ay + 1.2)])
    c.line(arm, w=.05 * s, col=WOOD_D * .7, taper=(0, .12), seed=11, tremor=.5, press=.3)
    c.line(arm + (0, .018 * s), w=.016 * s, col=WOOD_D * .5 + LANTC * .5, taper=(.3, .2), seed=19, tremor=.4)
    c.line(arm - (0, .02 * s), w=1.4, col=ink, taper=(.1, .2), seed=20, tremor=.6, press=.45)
    # Laterne: Bügel, Dach, Glas (oben verrußt), Rahmen mit Druck
    lx, ly = LANT; gw, gh = .085 * s, .13 * s
    c.line([(lx, ay + 2), (lx + .5, ly - gh - .06 * s)], w=1.4, col=ink, taper=(0, 0), seed=14, tremor=.4)
    c.fill([(lx - gw - 3, ly - gh + 1), (lx - 1, ly - gh - .075 * s), (lx + gw + 3, ly - gh)], rgb('#1c1826'))
    glass = [(lx - gw, ly - gh), (lx + gw, ly - gh), (lx + gw * .95, ly + gh), (lx - gw * .95, ly + gh)]
    c.fill(glass, rgb('#ffc46b'))
    c.shade([(lx - gw, ly - gh), (lx + gw, ly - gh), (lx + gw * .98, ly - gh * .55), (lx - gw * .98, ly - gh * .4)], rgb('#b8783a'), alpha=.8)
    c.shade(spl([(lx - gw * .6, ly + gh * .2), (lx - gw * .2, ly - gh * .1), (lx + gw * .1, ly + gh * .5), (lx - gw * .5, ly + gh * .8)], closed=True),
            rgb('#ffe0a0'), alpha=.5)
    for k_, (pa, pb) in enumerate(((glass[0], glass[3]), (glass[1], glass[2]), ((lx, ly - gh), (lx + .5, ly + gh)))):
        c.line([pa, pb], w=2.2 if k_ < 2 else 1.2, col=rgb('#1c1826'), taper=(0, 0), seed=15 + k_, tremor=.45, press=.35)
    c.fill([(lx - gw - 2, ly + gh), (lx + gw + 2, ly + gh + 1), (lx + gw + 1, ly + gh + 5), (lx - gw - 1, ly + gh + 5)], rgb('#1c1826'))
    return c.layer()


def cel_scarecrow():
    o = SCARE; s = o['s']; x, y = o['x'], o['y']
    c = Cel(int(1.8 * s), int(2.4 * s), int(x - .9 * s), int(y - 2.2 * s))
    body = FIGC * .7 + FOG * .3                          # gleicher Wert wie die Gestalt
    rim = body * .6 + CLOUD_L * .3
    P_ = lambda u, v: (x + u * s, y - v * s)
    r = np.random.default_rng(41)
    c.line(spl([P_(0, 0), P_(.015, 1.0), P_(.03, 1.9)]), w=.055 * s, col=body, taper=(0, .05), seed=41, tremor=.5)
    c.line(spl([P_(-.6, 1.18), P_(-.3, 1.36), P_(0, 1.47), P_(.64, 1.5)]), w=.04 * s, col=body, taper=(.05, .05), seed=42, tremor=.5)
    # Ärmel: Stoff hängt vom Querholz, unten in Fetzen
    for side in (-1, 1):
        top = [P_(side * u, 1.5 + .03 * u if side > 0 else 1.5 - .5 * u * u - .1 * u) for u in (.12, .35, .6)]
        frays = []
        for i in range(7):
            u = .6 - i * .075
            drop = 0 if side > 0 else .5 * u * u + .1 * u
            frays += [P_(side * (u + r.normal(0, .015)), 1.28 - drop - r.uniform(0, .16)), P_(side * (u - .035), 1.33 - drop + r.normal(0, .02))]
        c.fill(top + frays, body)
    # Mantel mit Fransen, leicht schief
    hem = []
    for i in range(12):
        u = .22 - i * .04
        hem += [P_(u + r.normal(0, .01), .82 - r.uniform(0, .2)), P_(u - .02, .92 + r.normal(0, .03))]
    c.fill([P_(-.19, 1.56), P_(.18, 1.6), P_(.25, 1.22)] + hem + [P_(-.27, 1.18)], body)
    c.shade([P_(.08, 1.6), P_(.18, 1.6), P_(.25, 1.22), P_(.2, .88), P_(.12, 1.1)], rim, alpha=.6)   # Mondseite, schwach
    # Sackkopf und zerdrückter Hut
    c.fill(spl([P_(-.1, 1.58), P_(-.12, 1.72), P_(-.01, 1.83), P_(.1, 1.74), P_(.08, 1.59)], closed=True), body * 1.1)
    c.fill(spl([P_(-.27, 1.8), P_(-.12, 1.86), P_(-.1, 1.97), P_(.04, 2.0), P_(.12, 1.9), P_(.28, 1.85), P_(.1, 1.81)], closed=True), body)
    c.line(spl([P_(.06, 1.99), P_(.14, 1.9), P_(.27, 1.85)]), w=1.0, col=rim, taper=(.3, .5), seed=43, tremor=.5)
    return c.layer()


def figure_pts(s, x, y):
    """Platzhalter der Gestalt im Körpermaß (m): 2,8 m, dünn, vorgebeugt, Arme bis unter die Knie."""
    P_ = lambda u, v: (x + u * s, y - v * s)
    return P_


def cel_figure():
    o = FIG; s = o['s']; x, y = o['x'], o['y']
    c = Cel(int(1.6 * s), int(3.1 * s), int(x - .9 * s), int(y - 3.0 * s))
    P_ = figure_pts(s, x, y)
    # Im Nebel: Wert angehoben wie bei der Vogelscheuche, oben noch mehr
    body_lo = FIGC * .7 + FOG * .3
    body_hi = FIGC * .58 + FOG * .42
    rim = LANTC * .35 * min(1.0, 8 * lantern_on(x, y - 1.4 * s, o['d'])) + FOG * .3
    # vorgebeugt, Schultern ungleich, Hals schräg nach vorn, kleiner Kopf
    torso = spl([P_(-.08, 1.32), P_(-.13, 1.6), P_(-.24, 1.9), P_(-.33, 2.0), P_(-.2, 2.12), P_(.0, 2.18),
                 P_(.1, 2.12), P_(.06, 1.86), P_(.05, 1.58), P_(.09, 1.32)], closed=True)
    legs = [spl([P_(-.05, 1.36), P_(-.07, .86), P_(-.09, .3), P_(-.12, 0)]), spl([P_(.05, 1.36), P_(.07, .85), P_(.05, .3), P_(.08, 0)])]
    neck = spl([P_(-.18, 2.1), P_(-.34, 2.27), P_(-.5, 2.38)])
    head = spl([P_(-.62, 2.4), P_(-.58, 2.5), P_(-.5, 2.5), P_(-.47, 2.42), P_(-.51, 2.34), P_(-.58, 2.34)], closed=True)
    arms = [spl([P_(-.3, 1.98), P_(-.46, 1.62), P_(-.55, 1.15), P_(-.56, .6)]), spl([P_(.07, 2.14), P_(.12, 1.75), P_(.13, 1.25), P_(.1, .72)])]
    fingers = [spl([P_(-.56, .62), P_(-.57 + k * .025, .48), P_(-.58 + k * .04, .34)]) for k in (-1, 0, 1)] + \
              [spl([P_(.1, .74), P_(.1 + k * .025, .6), P_(.11 + k * .04, .47)]) for k in (-1, 0, 1)]

    def draw(dx, col, grow):
        sh = lambda Q: np.asarray(Q) + (dx, 0)
        c.fill(sh(torso), col); c.fill(sh(head), col)
        for L in legs: c.line(sh(L), w=.07 * s + grow, col=col, taper=(0, .1), seed=51, tremor=.35)
        c.line(sh(neck), w=.055 * s + grow, col=col, taper=(0, 0), seed=52)
        for i, A in enumerate(arms): c.line(sh(A), w=(.06 if i == 0 else .05) * s + grow, col=col, taper=(.02, .7), seed=53 + i, tremor=.35, tmin=.35)
        for i, Fg in enumerate(fingers): c.line(sh(Fg), w=.018 * s + grow * .5, col=col, taper=(0, .6), seed=60 + i, tremor=.25)
    draw(-1.1, rim, .6)          # Randlicht nur auf der Laternenseite
    draw(0.0, body_lo, 0.0)
    eyes = [P_(-.585, 2.42), P_(-.51, 2.425)]
    return c.layer(), eyes


# ------------------------------------------------------------------ 4 Halme
def grass_strokes(seed=7):
    """Halme in Tiefenreihenfolge. Hüfthohes Korn, fast senkrecht; dichte Büschel vor Gestalt und Vogelscheuche;
    vorn eine dunkle Reihe hoher Halme mit Ähren als eigene Wertmasse (Repoussoir).
    -> P (n,5,2), halbe Breite, x0, y0, d, tg, Art (0 Feld, 1 vorn), r"""
    r = np.random.default_rng(seed)
    n = 24000
    y0 = YH + 9 + (H + 60 - YH) * r.random(n) ** 1.25
    x0 = r.uniform(-80, W + 80, n)
    hm = np.full(n, .95, f32)                                   # Halmhöhe in m
    kind = np.zeros(n, np.int8)
    groups = [(FIG, 180, .75, (1.15, 1.6)), (SCARE, 120, .9, (.9, 1.25))]
    for o, m, half, (h0, h1) in groups:                         # Büschel direkt vor den Figuren
        yy = o['y'] + r.uniform(1, 16, m); xx = o['x'] + r.uniform(-half, half, m) * o['s']
        y0 = np.r_[y0, yy]; x0 = np.r_[x0, xx]; hm = np.r_[hm, r.uniform(h0, h1, m)]; kind = np.r_[kind, np.zeros(m, np.int8)]
    m = 420                                                      # dunkle Reihe ganz vorn
    y0 = np.r_[y0, r.uniform(1010, 1160, m)]; x0 = np.r_[x0, r.uniform(-60, W + 60, m)]
    hm = np.r_[hm, r.uniform(.7, 1.2, m)]; kind = np.r_[kind, np.ones(m, np.int8)]
    tg = np.clip((y0 - YH) / (H - YH), 0, 1)
    pc, pw = path_geom(tg)
    onpath = np.abs(x0 - pc) < pw * (.45 + .3 * r.random(x0.size))   # Ränder von Halmen gebrochen, auch vorn
    keep = ~onpath | (r.random(y0.size) < .05)
    y0, x0, tg, hm, kind = y0[keep], x0[keep], tg[keep], hm[keep], kind[keep]
    o = np.argsort(y0, kind='stable'); y0, x0, tg, hm, kind = y0[o], x0[o], tg[o], hm[o], kind[o]
    near_path = np.abs(x0 - path_geom(tg)[0]) < path_geom(tg)[1] * 1.5
    hm = np.where(near_path, hm * r.uniform(.25, .55, hm.size), hm)      # am Wegrand niedergetreten
    d = depth(y0)
    cap = np.where(kind == 1, 210, 120)
    L = np.minimum(hm * F / d, cap) * r.uniform(.6, 1.12, y0.size)
    lean = .02 + .05 * np.sin(x0 * .004 + y0 * .011) + r.normal(0, .08, y0.size)
    ang = -np.pi / 2 + lean
    cx_ = x0 + np.cos(ang) * L / 2; cy_ = y0 + np.sin(ang) * L / 2
    Pp = arcs(cx_, cy_, ang, L, r.normal(.05, .14, y0.size), K=5)
    wd = np.clip(.012 * F / d, .45, 4.5) * r.uniform(.5, 1.6, y0.size)
    return Pp, wd, x0, y0, d, tg, kind, r


def ears(Pp, kind, r):
    """Ähren an den vorderen Halmen: kleine Blattstriche am oberen Ende."""
    sel = np.nonzero((kind == 1) & (r.random(kind.size) < .3))[0]
    tip = Pp[sel, -1]; prev = Pp[sel, -2]
    a = np.arctan2(tip[:, 1] - prev[:, 1], tip[:, 0] - prev[:, 0])
    ln = r.uniform(12, 40, sel.size) * r.uniform(.7, 1.2, sel.size)
    c = tip + np.c_[np.cos(a), np.sin(a)] * (ln / 2 - 4)[:, None]
    a = a + r.normal(0, .25, sel.size)                          # Ähren hängen verschieden
    E = arcs(c[:, 0], c[:, 1], a, ln, r.normal(0, .35, sel.size), K=4)
    col = (SHADOW * .55 + FIELD_D * .45)[None] * r.uniform(.6, 1.1, (sel.size, 1))
    return E, r.uniform(1.4, 3.2, sel.size).astype(f32), col.astype(f32)


def grass_colors(guide, x0, y0, d, tg, kind, r, Ig_at):
    xi = np.clip(x0, 0, W - 1).astype(int); yi = np.clip(y0 - 2, 0, H - 1).astype(int)
    base = guide[yi, xi]
    straw = FIELD_L * 1.1
    c = base * .7 + straw * .3 * (.3 + .7 * (1 - tg))[:, None]
    c = c * (.8 + .3 * r.random((x0.size, 1))) * (1 - .4 * smooth(.35, 1, tg))[:, None]
    c = c * (1 + LANTC * (1.6 * Ig_at)[:, None])
    dark = r.random(x0.size) < .3
    c[dark] *= .7
    front = kind == 1
    c[front] = (SHADOW * .5 + FIELD_D * .55)[None] * r.uniform(.6, 1.15, (front.sum(), 1)) * (1 + LANTC * (.6 * Ig_at[front])[:, None])
    c = jit_color(c, r, .01, .03, .06)
    fk = np.clip(fog_density(y0) * .9, 0, .8)[:, None]
    return (c * (1 - fk) + FOG * fk).astype(f32)


# ------------------------------------------------------------------ Platte
def build_plate(with_figure=True):
    """with_figure=False: dieselbe Platte ohne den Platzhalter der Gestalt (für Shots, die engine.gestalt benutzen)."""
    guide, lab = guide_and_labels()
    ang = angle_map(lab)
    sky = lab == 0
    img = P.repaint(guide, sizes=(36, 22, 13, 7), seed=1, angle=ang, lab=lab, mask=sky.astype(f32), aspect=7.0,
                    jit=(.004, .012, .012), op=.5, dry=.22, curve=.12, bristle=.03, thr=(0, 0, .004, .008), shape='round')
    img = P.repaint(guide, sizes=(14, 7, 3.5), seed=2, angle=ang, lab=lab, mask=(lab == 1).astype(f32), aspect=3.0,
                    jit=(.006, .02, .03), op=.92, dry=.1, curve=.3, start=img, thr=(0, .015, .02))
    img = P.repaint(guide, sizes=(16, 8, 4), seed=5, angle=ang, lab=lab, mask=(lab == 4).astype(f32), aspect=4.0,
                    jit=(.006, .02, .04), op=.85, dry=.2, curve=.3, start=img, thr=(0, .01, .015))
    img = P.repaint(guide, sizes=(22, 10, 5), seed=3, angle=ang, lab=lab, mask=(lab == 2).astype(f32), aspect=3.2,
                    jit=(.01, .03, .04), op=.9, dry=.14, curve=.4, start=img, thr=(0, .015, .02))

    # Nebel in waagrechten Bändern, hinter allem, was nah steht
    rn = np.random.default_rng(91)
    m = 2600
    fy = np.clip(YH + 6 + rn.normal(0, 38, m), 380, H)
    sel = rn.random(m) < .78
    fy[~sel] = 705 + rn.normal(0, 50, (~sel).sum())
    fx = rn.uniform(-200, W + 200, m)
    fl = rn.uniform(120, 420, m)
    fP = arcs(fx, fy, rn.normal(0, .02, m), fl, rn.normal(0, .06, m), K=5)
    sc = fog_scatter()[np.clip(fy, 0, H - 1).astype(int), np.clip(fx, 0, W - 1).astype(int)]
    fcol = (FOG[None] * rn.uniform(.85, 1.15, (m, 1)) + LANTC[None] * (.55 * sc)[:, None]).astype(f32)
    fop = (np.clip(fog_density(fy), 0, 1) * .09 * rn.uniform(.4, 1, m)).astype(f32)
    cv = Canvas(img=img)
    cv.strokes(fP, rn.uniform(5, 16, m).astype(f32), fcol, op=fop, dry=.35, seed=93, shape='round', bristle=.02)
    img = cv.img

    # Halme mit den Cels an ihrer Tiefe
    Pp, wd, x0, y0, d, tg, kind, r = grass_strokes()
    Ig = lantern_ground()
    Ig_at = Ig[np.clip(y0, 0, H - 1).astype(int), np.clip(x0, 0, W - 1).astype(int)]
    col = grass_colors(guide, x0, y0, d, tg, kind, r, Ig_at)
    op = np.where(kind == 1, .95, np.clip(.75 - .25 * tg, .45, 1)).astype(f32) * r.uniform(.7, 1, y0.size).astype(f32)
    cv = Canvas(img=img)
    fig, eyes = cel_figure()
    ev = [(SCARE['y'], cel_scarecrow()), (POST['y'], cel_post())] + ([(FIG['y'], fig)] if with_figure else [])
    events = sorted(ev, key=lambda e: e[0])
    i0 = 0
    for ey, layer in events + [(1e9, None)]:
        i1 = int(np.searchsorted(y0, ey))
        if i1 > i0:
            cv.strokes(Pp[i0:i1], wd[i0:i1], col[i0:i1], op=op[i0:i1], dry=.15, seed=70 + i0 % 97, shape='taper', bristle=.06)
        if layer is not None:
            cv.img = cv.img * (1 - layer[..., 3:4]) + layer[..., :3]
        i0 = i1
    E, ew, ec = ears(Pp, kind, r)
    cv.strokes(E, ew, ec, op=.9, dry=.1, seed=88, shape='leaf', bristle=.04)
    img = cv.img

    # Mond mit kleinen runden Strichen, innerhalb seines Randes
    rv = np.random.default_rng(17)
    bands = [(MOON[1] - 30, 2), (MOON[1] + 27, 4), (MOON[1] + 44, 3)]      # drei Bänder, je in Stücke gebrochen
    vx, vy, vl = [], [], []
    for by, m in bands:
        xs_ = np.sort(rv.uniform(MOON[0] - 170, MOON[0] + 150, m))
        vx += list(xs_); vy += list(by + rv.normal(0, 3, m)); vl += list(rv.uniform(70, 140, m))
    vx, vy, vl = map(np.asarray, (vx, vy, vl)); k = vx.size
    vP = arcs(vx, vy, rv.normal(0, .03, k), vl, rv.normal(0, .08, k))
    vcol = (CLOUD_D * rv.uniform(.8, 1.05, (k, 1)) + CLOUD_L * rv.uniform(.15, .45, (k, 1))).astype(f32)
    cvm = Canvas(img=img)
    cvm.strokes(vP, rv.uniform(10, 16, k).astype(f32), vcol, op=rv.uniform(.1, .18, k).astype(f32), dry=.6, seed=18, shape='round')
    img = cvm.img

    # Pigment, Papier
    hi = np.maximum(img - 1, 0)
    img = P.mottle(np.minimum(img, 1), amt=.035, seed=3, hue=.006)
    img = P.flat_dabs(img, n=110, seed=2, amt=.035)
    img = img * P.tooth(amt=.02) + hi
    return np.clip(img, 0, 1.3).astype(f32), np.array(eyes, f32).reshape(-1)


_built = {}


def built():
    if 'r' not in _built:
        _built['r'] = build_plate()
    return _built['r']


class Shot(Base):
    id = 'e00_s02'; n = 48
    finish = dict(grain=.016, hal=.28, vig=.38)
    qa_crops = [(int(LANT[0]), int(LANT[1]) + 60), (int(FIG['x']), int(FIG['y'] - 1.6 * FIG['s'])), (1455, 260)]

    def setup(self):
        self.base = plate(self.id, 'bild', VER, lambda: built()[0])
        self.eyes = plate(self.id, 'augen', VER, lambda: built()[1]).reshape(-1, 2)
        Ig = lantern_ground()
        self.warm = (self.base * LANTC * 2.0 * np.clip(Ig, 0, 1)[..., None] / (1 + 2.4 * Ig[..., None])).astype(f32)
        dl = np.hypot(GX - LANT[0], (GY - LANT[1]) * 1.1)
        self.glow = (LANTC * (.85 * np.exp(-dl / 11) + .30 * np.exp(-dl / 48) + .14 * np.exp(-dl / 200))[..., None]
                     + LANTC * (.10 * fog_scatter() * smooth(YH + 120, YH - 60, GY))[..., None]).astype(f32)
        dmn = np.hypot(GX - MOON[0], GY - MOON[1])
        self.mglow = (MOONC * (.07 * np.exp(-dmn / 34) + .05 * np.exp(-dmn / 120))[..., None]).astype(f32)
        self.flame = (CORE * np.exp(-(((GX - LANT[0]) / 2.6) ** 2 + ((GY - LANT[1] - 4) / 6.0) ** 2))[..., None]).astype(f32)
        # Die Welt atmet: Gras wiegt (Verschiebung wächst nach vorn), Nebel treibt waagrecht
        tg = np.clip((GY - YH) / (H - YH), 0, 1)
        self.sway = (2.2 * smooth(0, .3, tg) * (.4 + .6 * tg)).astype(f32)
        self.phase = (GX * .005 + GY * .013).astype(f32)
        self.drift = plate(self.id, 'treibnebel', VER, lambda: (smooth(.1, .9, fbm(H, W + 600, (220, 70), (1, .4), 81, aspect=5) * .5 + .5)
                                                                 * np.pad(fog_field(), ((0, 0), (0, 600)), mode='wrap') * .32).astype(f32))
        self.fogc = (FOG + LANTC * (.45 * fog_scatter())[..., None]).astype(f32)

    def light(self, f):
        r = np.random.default_rng(900 + f // 2)            # Flackern auf Zweiern
        return float(.9 + .1 * r.random() - (.12 if r.random() < .08 else 0))

    def frame(self, f):
        I = self.light(f)
        t = (f // 2) * 2 / 24.0                             # Gras und Nebel auf Zweiern
        dx = self.sway * (.7 * np.sin(2 * np.pi * .23 * t + self.phase) + .3 * np.sin(2 * np.pi * .51 * t + 1.7 * self.phase))
        img = cv2.remap(self.base, GX + dx, GY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        sh = int(t * 20) % 600                              # Nebel: 20 px pro Sekunde
        fa = self.drift[:, sh:sh + W][..., None]
        img = img * (1 - fa) + self.fogc * fa
        img = img + self.mglow + self.warm * (I - 1) * 1.5 + self.glow * I + self.flame * 1.6 * I
        for ex, ey in self.eyes:                            # zwei kleine Augenpunkte, kühl
            x0, y0 = int(ex) - 4, int(ey) - 4
            yy, xx = np.mgrid[y0:y0 + 9, x0:x0 + 9].astype(f32)
            g = np.exp(-((xx - ex) ** 2 + (yy - ey) ** 2) / .6)
            img[y0:y0 + 9, x0:x0 + 9] += (MOONC * .25 + LANTC * .12 * I) * g[..., None]
        return np.ascontiguousarray(img, dtype=f32)
