"""Werkzeugtest: kleinster Shot nach der Schnittstelle, für tools/still, sheet und render.

Kein Look-Vorbild: kein Pinsel, keine Engine-Malerei. Er zeigt nur das Muster:
unbewegte Platten in setup() über plate() cachen, pro Frame nur das Bewegte rechnen.
Laterne flackert, Nebelband treibt nach links, f60-f71 Licht aus.

  python tools/still.py e00_s00
  python tools/sheet.py e00_s00 --strip 56 8
  python tools/render.py e00_s00 --preview
"""
import numpy as np, cv2
from tools.shot import Shot as Base, plate, W, H
from engine.paint import rgb, fbm, smooth

LANT = (1260.0, 600.0)          # Laterne im Bild (px)


class Shot(Base):
    id = 'e00_s00'; n = 96
    finish = dict(grain=.035, hal=.30, vig=.38)
    qa_crops = [LANT, (520, 760), (960, 300)]

    def setup(self):
        self.base = plate(self.id, 'land', 'v1', self._land)
        self.fog = plate(self.id, 'nebel', 'v1', lambda: (fbm(H, W + 800, seed=51, aspect=.3) * .5 + .5).astype(np.float32))
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.hypot(x - LANT[0], (y - LANT[1]) * 1.6)
        self.glow = (rgb('#ffb458') * (.9 * np.exp(-d / 18) + .3 * np.exp(-d / 90) + .12 * np.exp(-d / 320))[..., None]).astype(np.float32)
        self.flame = np.exp(-(((x - LANT[0]) / 4) ** 2 + ((y - LANT[1]) / 9) ** 2))[..., None].astype(np.float32)
        self.band = np.exp(-((y - 640) / 70) ** 2)[..., None].astype(np.float32)

    def _land(self):
        y = np.mgrid[0:H, 0:W][0].astype(np.float32) / H
        sky = rgb('#0a0d16') * (1 - y[..., None] / .6) + rgb('#1c2230') * (y[..., None] / .6)
        field = rgb('#1f1c14') * (y[..., None] - .6) / .4 + rgb('#3b3424') * .25 * (1 - (y[..., None] - .6) / .4)
        img = np.where(y[..., None] < .6, sky, field)
        img += fbm(H, W, seed=3)[..., None] * .012
        return img.astype(np.float32)

    def light(self, f):
        if 60 <= f < 72:
            return 0.0
        r = np.random.default_rng(700 + f // 2)        # Flackern auf Zweiern
        return float(.85 + .15 * r.random())

    def frame(self, f):
        I = self.light(f)
        img = self.base.copy()
        sh = int(f * 3) % 800                            # Nebel treibt nach links
        fog = smooth(.45, .85, self.fog[:, sh:sh + W])[..., None] * self.band * .22
        img = img * (1 - fog) + (rgb('#363b45') + self.glow * .4 * I) * fog
        img += self.glow * I + rgb('#fff0c8') * self.flame * 1.4 * I
        if I == 0:
            img *= .35
        return np.ascontiguousarray(img, dtype=np.float32)
