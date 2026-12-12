"""Posenblatt der Gestalt -> qa/gestalt/posenblatt.jpg (und posenblatt_ferne.jpg, zittern.jpg).

  python tools/posenblatt.py

Reihe 1: Mensch 1,75 m zum Vergleich, stehen, neigen 0,5 (nur Kopf), neigen 1, greifen, halb verdeckt,
         alle in 9 m Abstand, je eine Laterne links vorn.
Reihe 2: stehen in 5 m, 15 m und 35 m, mit zunehmendem Nebel, Laterne und Mond.
Zittern: dieselbe Pose in f0–f11; die Zeichnung darf nur bei f0, f4, f8 wechseln.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.shot import QA, W, H          # noqa: E402
import numpy as np, cv2                  # noqa: E402
from engine import gestalt               # noqa: E402
from engine.cam import Camera3D          # noqa: E402
from engine.ink import Cel, spl          # noqa: E402
from engine.paint import rgb, f32, fbm   # noqa: E402
from engine import comp                  # noqa: E402

CAM = Camera3D((0, 0, 1.6), (0, 20, 1.45), 1500)


def backdrop(cam=CAM, fog_y=None):
    """Nachthimmel und Feld als ruhiger Grund (kein Look-Vorbild, nur Prüfgrund)."""
    hy = float(cam.project(np.array([0, 5000, 0]))[0][1])
    y = np.mgrid[0:H, 0:W][0].astype(f32)
    t = np.clip(y / hy, 0, 1)[..., None]
    sky = rgb('#0a0d16') * (1 - t) + rgb('#1c2230') * t
    g = np.clip((y - hy) / (H - hy), 0, 1)[..., None]
    ground = rgb('#2a2519') * (1 - g) + rgb('#141210') * g
    img = np.where(y[..., None] < hy, sky, ground).astype(f32)
    img += fbm(H, W, (80, 20), (1, .4), 3)[..., None] * .01
    fog = np.exp(-((y - hy - 8) / 30) ** 2)[..., None] * .5
    img = img * (1 - fog) + rgb('#363b45') * fog
    return img.astype(f32)


def lamp_glow(img, cam, P, k=1.0):
    (x, y), z = cam.project(np.asarray(P, float))
    yy, xx = np.mgrid[0:H, 0:W].astype(f32)
    d = np.hypot(xx - x, yy - y)
    img += rgb('#ffb458') * (k * (.9 * np.exp(-d / 6) + .25 * np.exp(-d / 40) + .06 * np.exp(-d / 220)))[..., None]
    pool = cam.project(np.asarray([P[0], P[1], 0.0]))[0]
    e = np.hypot((xx - pool[0]) / 260, (yy - pool[1]) / 45)
    img *= (1 + rgb('#ffb458') * (.8 * k * np.exp(-e * e))[..., None])


def human(img, cam, pos, h=1.75):
    """Grauer Mensch als Größenmaß."""
    s = float(cam.scale(np.array([pos[0], pos[1], 1.0])))
    (x, y), _ = cam.project(np.asarray(pos, float))
    P = lambda u, v: (x + u * s, y - v * s)
    c = Cel(int(.8 * s), int(2.0 * s), int(x - .4 * s), int(y - 1.9 * s))
    col = rgb('#4b5163')
    c.fill(spl([P(-.2, 1.45), P(-.22, .95), P(-.12, .9), P(-.1, 0), P(.1, 0), P(.12, .9), P(.22, .95), P(.2, 1.45)], closed=True), col)
    c.fill(spl([P(-.22, 1.42), P(0, 1.5), P(.22, 1.42), P(.15, 1.3), P(-.15, 1.3)], closed=True), col)
    c.ctx.arc(x, y - (h - .11) * s, .11 * s, 0, 6.3); c._src(col, 1); c.ctx.fill()
    from engine.ink import over_roi
    over_roi(img, c.rgba(), c.ox, c.oy)


def trunk(img, cam, pos, w=.32):
    """Baumstamm als Deckung für 'halb verdeckt'."""
    s = float(cam.scale(np.array([pos[0], pos[1], 1.0])))
    (x, y), _ = cam.project(np.asarray(pos, float))
    r = np.random.default_rng(5)
    vs = np.linspace(-.1, 3.6, 12)
    left = np.c_[x - w / 2 * s + r.normal(0, 1.5, vs.size), y - vs * s]
    right = np.c_[x + w / 2 * s + r.normal(0, 1.5, vs.size), y - vs * s]
    c = Cel(int((w + .4) * s), int(4 * s), int(x - (w / 2 + .2) * s), int(y - 3.8 * s))
    c.fill(np.vstack([spl(left), spl(right)[::-1]]), rgb('#15131a'))
    c.line(spl(right), w=2.0, col=rgb('#3a3036'), taper=(.2, .2), seed=3, tremor=.5)
    from engine.ink import over_roi
    over_roi(img, c.rgba(), c.ox, c.oy)


def label(img8, text, x, y):
    cv2.putText(img8, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, .7, (205, 200, 190), 1, cv2.LINE_AA)


def sheet_poses(f=0):
    img = backdrop()
    d = 9.0
    items = [('Mensch 1,75 m', None), ('stehen', ('stehen', 1)), ('neigen 0,5', ('neigen', .5)),
             ('neigen 1', ('neigen', 1)), ('greifen', ('greifen', 1)), ('halb verdeckt', ('halb', 1))]
    xs = np.linspace(-4.6, 4.4, len(items))
    labels = []
    for (name, pz), x in zip(items, xs):
        pos = (x, d, 0.0)
        if pz is None:
            human(img, CAM, pos)
        else:
            L = (x - 1.3, d - .6, 1.5)
            lamp_glow(img, CAM, L, .8)
            gestalt.draw(img, CAM, pos, pz[0], f, [gestalt.lamp(L), gestalt.moon()], amount=pz[1], lean=-1, seed=1)
            if pz[0] == 'halb':
                trunk(img, CAM, (x + .02, d - .05, 0), w=.52)  # Deckung: alles hinter u = 0,24 (lean=-1: rechts davon)
        labels.append((name, int(CAM.project(np.array([x, d, 0.0]))[0][0])))
    out = comp.to8(np.clip(comp.finish(img, f, grain=.012, hal_amt=.25, vig=.3, halation='#ff9a6a'), 0, 1), f)[..., ::-1].copy()
    for name, x in labels:
        label(out, name, x - 60, H - 40)
    return out


def sheet_far(f=0):
    img = backdrop()
    labels = []
    for x, d, fog, name in ((-1.9, 5.0, 0.0, '5 m'), (.6, 15.0, (.12, .3), '15 m, Nebel'), (6.5, 35.0, (.3, .55), '35 m, dichter Nebel')):
        L = (x - 1.2, d - .7, 1.5)
        lamp_glow(img, CAM, L, .7)
        gestalt.draw(img, CAM, (x, d, 0), 'stehen', f, [gestalt.lamp(L), gestalt.moon()], lean=1 if x > 0 else -1, fog=fog, seed=2)
        labels.append((name, int(CAM.project(np.array([x, d, 0.0]))[0][0])))
    out = comp.to8(np.clip(comp.finish(img, f, grain=.012, hal_amt=.25, vig=.3, halation='#ff9a6a'), 0, 1), f)[..., ::-1].copy()
    for name, x in labels:
        label(out, name, x - 50, H - 40)
    return out


def sheet_boil():
    """f0..f11 als Ausschnitt nebeneinander: Wechsel nur bei f0, f4, f8."""
    tiles = []
    for f in range(12):
        img = backdrop()
        L = (-1.3, 8.4, 1.5)
        gestalt.draw(img, CAM, (0, 9, 0), 'stehen', f, [gestalt.lamp(L)], lean=-1, seed=1, shadow=False)
        t = comp.to8(np.clip(img, 0, 1), 0)[300:640, 820:1010, ::-1].copy()
        label(t, f'f{f}', 6, 24)
        tiles.append(t)
    return np.vstack([np.hstack(tiles[:6]), np.hstack(tiles[6:])])


if __name__ == '__main__':
    d = os.path.join(QA, 'gestalt')
    os.makedirs(d, exist_ok=True)
    cv2.imwrite(os.path.join(d, 'posenblatt.jpg'), sheet_poses(), [cv2.IMWRITE_JPEG_QUALITY, 92])
    cv2.imwrite(os.path.join(d, 'posenblatt_ferne.jpg'), sheet_far(), [cv2.IMWRITE_JPEG_QUALITY, 92])
    cv2.imwrite(os.path.join(d, 'zittern.jpg'), sheet_boil(), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('qa/gestalt: posenblatt.jpg, posenblatt_ferne.jpg, zittern.jpg')
