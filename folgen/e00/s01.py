"""Testshot (Bibel, Reihenfolge Schritt 3): 7 s, Kriechfahrt auf die Gestalt zu, die Laterne flackert,
das Licht geht kurz aus, danach steht die Gestalt einen Schritt näher. Harter Schnitt auf Schwarz.

Die Welt kommt aus dem geprüften Standbild e00_s02 (ohne dessen Platzhalter), die Gestalt aus engine.gestalt.
Eine Kamera mit Hauptpunkt auf dem Horizont des Standbilds macht Meter und Bildpunkte deckungsgleich.
Die Halme vor der Gestalt liegen als eigene Ebene vor, damit sie in jedem Frame vor ihr stehen.

Zeitplan (Frames, 24 fps):
    0– 83  Laterne flackert ruhig; die Gestalt steht bei A, ab f56 neigt sich der Kopf (auf Vierern)
   84– 95  die Laterne stottert
   96–113  Licht aus; ab f102 nur zwei Augenpunkte im Dunkel
  114–119  die Laterne fängt sich wieder; die Gestalt steht jetzt bei B, einen Schritt näher
  148      der Kopf neigt sich weiter
  160–167  Schwarz
Ton: ton() liefert Wind, Drone, Laternenknistern, Stille vor dem Schrecken, das Wiederaufflammen.
"""
import os, math, importlib.util
import numpy as np, cv2
from tools.shot import Shot as Base, plate, W, H, FPS
from engine import gestalt
from engine.cam import Camera3D
from engine.paint import rgb, f32, Canvas, smooth

_spec = importlib.util.spec_from_file_location('e00_feld', os.path.join(os.path.dirname(__file__), 's02.py'))
feld = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(feld)

N = 168
DARK0, DARK1, EYES_IN_DARK, CUT = 96, 114, 102, 160
CAM = Camera3D((0, 0, feld.EYE), (0, 100, feld.EYE), feld.F, cy=feld.YH)       # deckungsgleich mit dem Standbild
POS_A = (float(feld.world_x(feld.FIG['x'], feld.FIG['d'])), feld.FIG['d'], 0.0)  # wo im Standbild der Platzhalter stand
POS_B = (2.3, 25.5, 0.0)                                                        # einen Schritt näher, leicht zum Weg
LAMP_W = tuple(float(v) for v in feld.LW)


def rnd(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def lantern(f):
    """Helligkeit der Laterne: ruhiges Flackern, Stottern, aus, Wiederaufflammen."""
    if DARK0 <= f < DARK1:
        return 0.0
    b = .93 + .05 * math.sin(f * .9) + .04 * math.sin(f * 2.3 + 1) + .06 * (rnd(f * 7.0) - .5)
    if 84 <= f < DARK0:
        b *= [1, .6, .95, .3, .8, .15, .7, .5, .1, .4, .05, 0][f - 84]
    if DARK1 <= f < 120:
        b *= [.2, 0, .5, .15, .8, .95][f - DARK1]
    return max(0.0, b)


def neigen_at(f):
    """Neigung auf Vierern: bei A sinkt ab f56 der Kopf vor das helle Nebelband, bei B ist sie tiefer gebeugt, ab f148 noch mehr."""
    g = gestalt.fours(f)
    if f < DARK0:
        return 0.0 if g < 56 else min(.62, (g - 52) / 4 * .09)
    return .58 if g < 148 else .7


def occluder(guide, foot_y, x_lo, x_hi):
    """Halme vor einem Fußpunkt als premultiplizierte RGBA-Ebene (dieselben Striche wie in der Platte)."""
    Pp, wd, x0, y0, d, tg, kind, r = feld.grass_strokes()
    Ig = feld.lantern_ground()
    Ig_at = Ig[np.clip(y0, 0, H - 1).astype(int), np.clip(x0, 0, W - 1).astype(int)]
    col = feld.grass_colors(guide, x0, y0, d, tg, kind, r, Ig_at)
    op = np.where(kind == 1, .95, np.clip(.75 - .25 * tg, .45, 1)).astype(f32) * r.uniform(.7, 1, y0.size).astype(f32)
    sel = (y0 > foot_y) & (x0 > x_lo) & (x0 < x_hi) & (Pp[:, :, 1].min(1) < foot_y)   # nur, was vor die Figur ragt
    out = []
    for bg in (0.0, 1.0):                          # einmal auf Schwarz, einmal auf Weiß -> Farbe und Deckkraft
        cv = Canvas(img=np.full((H, W, 3), bg, f32))
        cv.strokes(Pp[sel], wd[sel], col[sel], op=op[sel], dry=.15, seed=70, shape='taper', bristle=.06)
        out.append(cv.img)
    a = np.clip(1 - (out[1] - out[0]).mean(-1), 0, 1)
    return np.dstack([out[0], a]).astype(f32)


def tuft(guide, pos, n=170, seed=11):
    """Dichter, hoher Halmbüschel vor einem Standort; gehört zur Landschaft, steht in jedem Frame."""
    r = np.random.default_rng(seed)
    (fx, fy), _ = CAM.project(np.asarray(pos))
    s_ = float(CAM.scale(np.asarray(pos) + (0, 0, 1.0)))
    y0 = fy + r.uniform(1, 14, n); x0 = fx + r.uniform(-.75, .75, n) * s_
    d = feld.depth(y0)
    L = r.uniform(1.05, 1.5, n) * feld.F / d
    ang = -np.pi / 2 + r.normal(.02, .08, n)
    P = feld.arcs(x0 + np.cos(ang) * L / 2, y0 + np.sin(ang) * L / 2, ang, L, r.normal(.05, .14, n), K=5)
    wd = (np.clip(.012 * feld.F / d, .45, 4.5) * r.uniform(.5, 1.6, n)).astype(f32)
    tg = np.clip((y0 - feld.YH) / (H - feld.YH), 0, 1)
    Ig = feld.lantern_ground()
    Ig_at = Ig[np.clip(y0, 0, H - 1).astype(int), np.clip(x0, 0, W - 1).astype(int)]
    col = feld.grass_colors(guide, x0, y0, d, tg, np.zeros(n, np.int8), r, Ig_at)
    out = []
    for bg in (0.0, 1.0):
        cv = Canvas(img=np.full((H, W, 3), bg, f32))
        cv.strokes(P, wd, col, op=r.uniform(.6, .9, n).astype(f32), dry=.15, seed=seed, shape='taper', bristle=.06)
        out.append(cv.img)
    a = np.clip(1 - (out[1] - out[0]).mean(-1), 0, 1)
    return np.dstack([out[0], a]).astype(f32)


class Shot(Base):
    id = 'e00_s01'; n = N
    finish = dict(grain=.016, hal=.28, vig=.4)
    qa_crops = [(int(feld.LANT[0]), int(feld.LANT[1]) + 60), (1090, 560), (1120, 600)]

    def setup(self):
        self.base = plate(self.id, 'feld', feld.VER, lambda: feld.build_plate(with_figure=False)[0])

        def occ(pos):
            def build():
                guide, _ = feld.guide_and_labels()
                (fx, fy), _ = CAM.project(np.asarray(pos))
                return occluder(guide, fy, fx - 120, fx + 120)
            return build
        self.occ = {'A': plate(self.id, 'halme_a', feld.VER, occ(POS_A)), 'B': plate(self.id, 'halme_b', feld.VER, occ(POS_B))}
        self.tuft = plate(self.id, 'bueschel_b', feld.VER + '2', lambda: tuft(feld.guide_and_labels()[0], POS_B))
        Ig = feld.lantern_ground()
        # Laternenlicht in der Platte: Farbe ist unbeleuchtet * (1 + Laterne * k * Ig); durch diesen Anteil teilen
        self.lit = (feld.LANTC * 1.8 * Ig[..., None]).astype(f32)
        self.near = smooth(feld.YH + 30, feld.YH + 260, feld.GY)[..., None].astype(f32)
        self.warmm = np.clip(Ig * 4.0, 0, 1)[..., None].astype(f32)      # wo die Laterne den Boden färbt
        self.warm = (self.base * feld.LANTC * 2.0 * np.clip(Ig, 0, 1)[..., None] / (1 + 2.4 * Ig[..., None])).astype(f32)
        GX, GY = feld.GX, feld.GY
        dl = np.hypot(GX - feld.LANT[0], (GY - feld.LANT[1]) * 1.1)
        self.glow = (feld.LANTC * (.85 * np.exp(-dl / 11) + .30 * np.exp(-dl / 48) + .14 * np.exp(-dl / 200))[..., None]
                     + feld.LANTC * (.10 * feld.fog_scatter() * smooth(feld.YH + 120, feld.YH - 60, GY))[..., None]).astype(f32)
        self.flame = (feld.CORE * np.exp(-(((GX - feld.LANT[0]) / 2.6) ** 2 + ((GY - feld.LANT[1] - 4) / 6.0) ** 2))[..., None]).astype(f32)
        dmn = np.hypot(GX - feld.MOON[0], GY - feld.MOON[1])
        self.mglow = (feld.MOONC * (.07 * np.exp(-dmn / 34) + .05 * np.exp(-dmn / 120))[..., None]).astype(f32)
        tg = np.clip((GY - feld.YH) / (H - feld.YH), 0, 1)
        self.sway = (2.2 * smooth(0, .3, tg) * (.4 + .6 * tg)).astype(f32)
        self.phase = (GX * .005 + GY * .013).astype(f32)
        self.drift = plate(self.id, 'treibnebel', feld.VER, lambda: (smooth(.1, .9, feld.fbm(H, W + 600, (220, 70), (1, .4), 81, aspect=5) * .5 + .5)
                                                                      * np.pad(feld.fog_field(), ((0, 0), (0, 600)), mode='wrap') * .32).astype(f32))
        self.fogc0 = np.broadcast_to(feld.FOG, (H, W, 3)).astype(f32)
        self.fogcL = (feld.LANTC * (.45 * feld.fog_scatter())[..., None]).astype(f32)
        # Laternenschein, der in Nebel und Feld der Platte gemalt ist: nimmt mit der Flamme ab
        self.scat = np.clip(feld.fog_scatter() * (feld.fog_field() * 1.6 + .25), 0, 1)[..., None].astype(f32)
        self.GX, self.GY = GX, GY
        # Glas der Laterne: in der Platte hell gemalt, muss mit der Flamme dunkel werden
        s_ = feld.POST['s']; gw, gh = .085 * s_, .13 * s_
        gm = ((np.abs(GX - feld.LANT[0]) < gw) & (np.abs(GY - feld.LANT[1]) < gh)).astype(f32)
        self.glass = cv2.GaussianBlur(gm, (0, 0), 1.0)[..., None]

    def frame(self, f):
        if f >= CUT:
            return np.full((H, W, 3), .012, f32)
        I = lantern(f)
        t = (f // 2) * 2 / FPS                                       # Gras und Nebel auf Zweiern
        dx = self.sway * (.7 * np.sin(2 * np.pi * .23 * t + self.phase) + .3 * np.sin(2 * np.pi * .51 * t + 1.7 * self.phase))
        img = cv2.remap(self.base, self.GX + dx, self.GY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        Ic = min(I, 1.0)
        litk = (1 + self.lit * Ic) / (1 + self.lit)                  # Laternenlicht auf Boden und Halmen folgt der Flamme
        img = img * litk
        img = img * (1 - self.scat * (1 - Ic) * .45)                  # warmer Nebelhof geht mit
        img = img * (1 - .28 * (1 - Ic) * self.near)                   # das nahe Feld wird dunkler, Himmel und Horizont nicht
        if Ic < 1:                                                     # ohne Laterne nur kühles Mondlicht auf dem Stroh
            k = (1 - Ic) * np.clip(.35 * self.near + .6 * self.warmm, 0, .85)
            lum = img.mean(-1, keepdims=True)
            img = img * (1 - k) + lum * feld.MOONC / feld.MOONC.mean() * k
        ember = .45 * math.exp(-(f - DARK0) / 3.0) if DARK0 <= f < DARK1 else 0.0   # Glas glimmt kurz nach
        g_ = max(min(I, 1.0), ember)
        img = img * (1 - self.glass * (1 - g_) * .85)

        # die Gestalt, dann die Halme davor
        # A bis zum Dunkel; im Dunkel sinkt A über sechs Frames weg, danach bleibt bei B nur ein kaum sichtbarer Rest
        if f < DARK0 + 6:
            key, pos, fog = 'A', POS_A, (.3, .45)
            opa = 1.0 if f < DARK0 else 1 - (f - DARK0 + 1) / 6 * .9
        else:
            key, pos, fog = 'B', POS_B, (.2, .38)
            opa = .1 if f < DARK1 else 1.0
        light = [gestalt.lamp(LAMP_W, i=max(I, .02)), gestalt.moon(i=.3)]
        r = gestalt.cel(CAM, pos, 'neigen', f, light, amount=neigen_at(f), lean=-1, fog=fog, seed=7, shadow=False)
        if r['rgba'] is not None:
            from engine.ink import over_roi
            over_roi(img, r['rgba'], r['ox'], r['oy'], opacity=opa)
        for layer in (self.occ[key], self.tuft):
            oc = cv2.remap(layer, self.GX + dx, self.GY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            img = img * (1 - oc[..., 3:4]) + oc[..., :3] * litk * (1 - .28 * (1 - Ic) * self.near)

        # treibender Nebel davor
        sh = int(t * 20) % 600
        fa = self.drift[:, sh:sh + W][..., None]
        img = img * (1 - fa) + (self.fogc0 + self.fogcL * I) * fa
        img = img + self.mglow + self.glow * I + self.flame * 1.6 * I

        # Augen: spiegeln die Laterne; im Dunkel bleiben sie als Einziges
        if f < DARK0 or f >= EYES_IN_DARK:
            pos = POS_A if f < DARK0 else POS_B
            dark = DARK0 <= f < DARK1
            amp = .7 * smooth(EYES_IN_DARK, EYES_IN_DARK + 5, f) if dark else .1 * min(I, 1.0)   # hell: kaum zu sehen
            ev = gestalt.cel(CAM, pos, 'neigen', f, [gestalt.lamp(LAMP_W, i=1.0)], amount=neigen_at(f), lean=-1,
                             seed=7, shadow=False)['eyes']
            if len(ev) == 2:
                mx, my = (ev[0][0] + ev[1][0]) / 2, (ev[0][1] + ev[1][1]) / 2
                tilt = .15                                            # ein Augenpaar: waagrecht, kaum gekippt, 4,5 px
                pts = [(mx - 2.25 * math.cos(tilt), my + 2.25 * math.sin(tilt)), (mx + 2.25 * math.cos(tilt), my - 2.25 * math.sin(tilt))]
                x0, y0 = int(mx) - 14, int(my) - 14
                yy, xx = np.mgrid[y0:y0 + 29, x0:x0 + 29].astype(f32)
                g = np.zeros_like(xx)
                for ex, ey in pts:
                    r2 = (xx - ex) ** 2 + (yy - ey) ** 2
                    g += np.exp(-r2 / (2 * .8 ** 2)) + (.1 if dark else .03) * np.exp(-r2 / (2 * 3.5 ** 2))
                img[y0:y0 + 29, x0:x0 + 29] += rgb('#ffd9a0') * (amp * g)[..., None]

        # Kriechfahrt: langsam aufs Feld zu, auf Einern
        u = f / N
        z = 1.0 + .07 * (u * u * (3 - 2 * u) * .35 + u * .65)
        cx, cy = 960 + 90 * u, feld.YH                               # Horizont bleibt stehen, der Boden kommt näher
        M = np.array([[z, 0, 960 - cx * z], [0, z, 540 - cy * z]], np.float32)
        img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return np.ascontiguousarray(img, dtype=f32)

    def ton(self, sr=48000):
        """Stereo-Ton zum Shot (float, -1..1), Zeitmarken aus denselben Konstanten wie das Bild."""
        from scipy.signal import butter, sosfilt
        n = int(N / FPS * sr); t = np.arange(n) / sr; r = np.random.default_rng(5)
        ss = lambda a, b, x: smooth(a, b, x)

        def band(lo, hi, seed):
            x = sosfilt(butter(2, [lo, hi], btype='band', fs=sr, output='sos'), np.random.default_rng(seed).normal(0, 1, n))
            return x / np.abs(x).max()
        gust = .55 + .45 * np.sin(2 * np.pi * .13 * t + 1) * np.sin(2 * np.pi * .07 * t + .4)
        windL, windR = band(150, 900, 1) * gust, band(150, 900, 2) * gust
        grass = band(1500, 2200, 3) * (.5 + .5 * np.sin(2 * np.pi * .21 * t))
        drone = .5 * np.sin(2 * np.pi * 55 * t) + .35 * np.sin(2 * np.pi * 55.6 * t) + .2 * np.sin(2 * np.pi * 82.4 * t + .3)
        t1 = DARK1 / FPS
        after = ss(t1, t1 + .05, t)
        drone = drone * ss(0, 2.5, t) * (1 + .6 * after) + after * .35 * np.sin(2 * np.pi * 58.3 * t) * np.exp(-(t - t1).clip(0) / 3)
        duck = 1 - .9 * ss(3.85, 4.0, t) * (1 - ss(t1 - .02, t1, t))          # Stille vor dem Schrecken
        crack = np.zeros(n)
        for fr in range(N):
            if DARK0 <= fr < DARK1 or fr >= CUT:
                continue
            rate = 30 if (84 <= fr < DARK0 or DARK1 <= fr < 120) else 5
            for _ in range(r.poisson(rate / FPS)):
                i = int((fr + r.random()) / FPS * sr); L = int(sr * .004)
                if i + L < n:
                    crack[i:i + L] += r.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 4)) * r.uniform(.3, 1)
        crack = sosfilt(butter(2, 1800, btype='high', fs=sr, output='sos'), crack)
        tt = (t - t1).clip(0); on = t >= t1
        whump = sosfilt(butter(2, 400, btype='low', fs=sr, output='sos'), r.normal(0, 1, n)) * on * np.exp(-tt / .09)
        whump /= np.abs(whump).max() + 1e-9
        thud = on * np.sin(2 * np.pi * (48 * tt - 12 * tt * tt)) * np.exp(-tt / .35)
        mono = .12 * drone * (.12 + .88 * duck) + .05 * grass * duck + .16 * crack / (np.abs(crack).max() + 1e-9) + .25 * whump + .55 * thud
        mix = np.stack([mono + .25 * windL * duck, mono + .25 * windR * duck], 1)
        mix *= 1 - ss(CUT / FPS - .005, CUT / FPS, t)[:, None]               # harter Schnitt mit dem Bild
        return (mix / np.abs(mix).max() * .7).astype(np.float32), sr
