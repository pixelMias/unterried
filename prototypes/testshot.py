"""Testshot "Feld bei Nacht": 7 s, 24 fps, 1920x1080, pure code.
Lantern flickers, goes out, only the eyes remain - when the light returns the figure stands closer.
  python seq.py stills 20 70 100 125 155   -> qa/*.jpg
  python seq.py render                      -> testshot.mp4 (with synthesized sound)"""
import math, sys, time, os, subprocess
import numpy as np, cv2, cairocffi as cairo
from multiprocessing import Pool
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

cv2.setNumThreads(1)
W, H, S = 1920, 1080, 1.2
PW, PH = int(W * S), int(H * S)
FPS, N = 24, 168
HZ = 605.0
LANT, LFOOT = (615.0, 615.0), (615.0, 848.0)
WARM = np.array([1.0, 0.60, 0.27], np.float32)
AMB = np.array([0.14, 0.16, 0.21], np.float32)
FOGC = np.array([0.21, 0.23, 0.27], np.float32)
FIG_A, FIG_B = (1034.0, 748.0, 205.0), (905.0, 815.0, 345.0)
DARK0, DARK1 = 96, 114          # lantern out
EYES_IN_DARK = 102
CUT = 160                        # hard cut to black


def fbm(h, w, base, octv, seed, aspect=1.0, gain=0.5):
    r = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octv):
        gh = max(2, int(base * 2 ** o)); gw = max(2, int(base * 2 ** o * w / h * aspect))
        acc += amp * cv2.resize(r.random((gh, gw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= gain
    return acc / tot


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def rnd(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453; return x - math.floor(x)


Yp, Xp = np.mgrid[0:PH, 0:PW].astype(np.float32)
Xd, Yd = Xp / S, Yp / S


# ------------------------------------------------------------------ cairo <-> numpy
def to_surf(a):
    h, w = a.shape[:2]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    buf = np.ndarray((h, s.get_stride() // 4, 4), np.uint8, buffer=s.get_data())
    u = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    buf[:, :w, 0] = u[..., 2]; buf[:, :w, 1] = u[..., 1]; buf[:, :w, 2] = u[..., 0]; buf[:, :w, 3] = 255
    s.mark_dirty(); return s


def from_surf(s, alpha=False):
    s.flush(); h, w = s.get_height(), s.get_width()
    buf = np.ndarray((h, s.get_stride() // 4, 4), np.uint8, buffer=s.get_data())
    rgb = buf[:, :w, 2::-1].astype(np.float32) / 255
    return (rgb, buf[:, :w, 3].astype(np.float32) / 255) if alpha else rgb


def ctx(s, ox=0.0, oy=0.0):
    c = cairo.Context(s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.translate(-ox, -oy); c.scale(S, S); return c


# ------------------------------------------------------------------ world (design coords 1920x1080)
FN = 0.25 + 1.1 * fbm(PH, PW, 2, 5, 31, aspect=0.3)


def fog_at(y, x):
    f = 0.8 * math.exp(-((y - 608) / 62) ** 2) + 0.3 * math.exp(-((y - 720) / 110) ** 2)
    return min(0.95, f * float(FN[int(min(PH - 1, max(0, y * S))), int(min(PW - 1, max(0, x * S)))]))


def mixfog(c, y, x, k, I):
    f = fog_at(y, x) * k
    fc = FOGC + WARM * 0.55 * math.exp(-math.hypot(x - LANT[0], y - LANT[1]) / 260) * I
    return tuple(float(v) for v in np.clip(np.array(c) * (1 - f) + fc * f, 0, 1))


def vgrad(ytop, ybot, x, col, k, I):
    g = cairo.LinearGradient(0, ytop, 0, ybot)
    for i in range(6):
        y = ytop + (ybot - ytop) * i / 5
        g.add_color_stop_rgb(i / 5, *mixfog(col, y, x, k, I))
    return g


def base_plate(I):
    t = np.clip(Yd / HZ, 0, 1) ** 1.5
    img = (np.array([0.04, 0.05, 0.08]) * (1 - t)[..., None] + np.array([0.13, 0.145, 0.18]) * t[..., None]).astype(np.float32)
    dm = np.hypot(Xd - 1460, Yd - 190)
    cl = fbm(PH, PW, 3, 6, 11, aspect=0.33); cov = ss(0.42, 0.68, cl); thick = ss(0.55, 0.85, cl)
    cloud = np.array([0.045, 0.05, 0.065]) + np.array([0.42, 0.44, 0.47]) * (np.exp(-dm / 430) * 0.85 * (1 - thick))[..., None]
    img = img * (1 - 0.88 * cov[..., None]) + cloud * (0.88 * cov[..., None])
    moon = (ss(36, 31, dm) * 0.72)[..., None] * np.array([0.88, 0.9, 0.86])
    glow = (np.exp(-dm / 120) * 0.22 + np.exp(-dm / 45) * 0.25)[..., None] * np.array([0.7, 0.75, 0.8])
    img += (moon + glow) * (1 - 0.75 * cov[..., None])
    xs = np.arange(PW, dtype=np.float32) / S
    ridge = 18 + 30 * cv2.resize(np.random.default_rng(3).random((1, 14)).astype(np.float32), (PW, 1), interpolation=cv2.INTER_CUBIC)[0]
    r = np.random.default_rng(7); trees = np.zeros(PW, np.float32)
    for _ in range(260):
        xc = r.uniform(-40, W + 40); w = r.uniform(10, 30); h = r.uniform(25, 85)
        trees = np.maximum(trees, h * np.clip(1 - np.abs(xs - xc) / w, 0, 1) ** 1.15)
    top = HZ - 8 - np.maximum(ridge, trees)
    img[(Yd >= top[None, :]) & (Yd <= HZ + 2)] = np.array([0.03, 0.036, 0.048])
    g = Yd > HZ
    tg = np.clip((Yd - HZ) / (H - HZ), 0, 1)
    tex = 0.7 + 0.6 * fbm(PH, PW, 6, 5, 21, aspect=0.25)
    cx = 985 + 330 * tg ** 1.8; hw = 5 + 210 * tg ** 1.35
    pth = ss(1.0, 0.75, np.abs(Xd - cx) / np.maximum(hw, 1))
    alb = (np.array([0.30, 0.26, 0.18]) * (1 - pth)[..., None] + np.array([0.46, 0.41, 0.34]) * pth[..., None]) * tex[..., None]
    Ig = 1.7 / (1 + (np.hypot(Xd - LFOOT[0], (Yd - LFOOT[1]) * 2.3) / 175) ** 2)
    ground = alb * (AMB + WARM * (Ig * I)[..., None])
    far = ss(0.0, 0.25, tg)[..., None]
    ground = ground * far + np.array([0.075, 0.08, 0.09]) * (1 - far)
    img[g] = ground[g]
    F = (0.8 * np.exp(-((Yd - 608) / 62) ** 2) + 0.3 * np.exp(-((Yd - 720) / 110) ** 2)) * FN * ss(450, 545, Yd)
    fogcol = FOGC + WARM * (0.55 * np.exp(-np.hypot(Xd - LANT[0], Yd - LANT[1]) / 260) * I)[..., None]
    F = np.clip(F, 0, 0.95)[..., None]
    return (img * (1 - F) + fogcol * F).astype(np.float32)


def scarecrow(cr, x, y, h, I):
    cr.set_source(vgrad(y - h, y, x, (0.035, 0.038, 0.046), 0.5, I))
    cr.set_line_width(h * 0.035); cr.move_to(x, y); cr.line_to(x, y - h * 0.9); cr.stroke()
    cr.set_line_width(h * 0.03); cr.move_to(x - h * 0.32, y - h * 0.7); cr.line_to(x + h * 0.3, y - h * 0.72); cr.stroke()
    cr.move_to(x - h * 0.3, y - h * 0.72); cr.line_to(x + h * 0.28, y - h * 0.74)
    cr.line_to(x + h * 0.2, y - h * 0.42); cr.line_to(x + h * 0.06, y - h * 0.5); cr.line_to(x - h * 0.05, y - h * 0.38)
    cr.line_to(x - h * 0.18, y - h * 0.47); cr.line_to(x - h * 0.27, y - h * 0.55); cr.close_path(); cr.fill()
    cr.arc(x + 1, y - h * 0.84, h * 0.075, 0, 2 * math.pi); cr.fill()
    cr.move_to(x - h * 0.13, y - h * 0.88); cr.line_to(x + 1, y - h * 1.02); cr.line_to(x + h * 0.14, y - h * 0.88); cr.close_path(); cr.fill()


def post(cr, I):
    px, ptop, pfoot = 560.0, 553.0, 845.0
    g = cairo.LinearGradient(0, ptop, 0, pfoot)
    g.add_color_stop_rgb(0, 0.06, 0.045, 0.035); g.add_color_stop_rgb(1, 0.035, 0.03, 0.025)
    cr.set_source(g); cr.move_to(px - 6, ptop); cr.line_to(px + 6, ptop); cr.line_to(px + 7.5, pfoot); cr.line_to(px - 7.5, pfoot); cr.close_path(); cr.fill()
    if I > 0:
        lit = cairo.LinearGradient(0, ptop, 0, pfoot)
        lit.add_color_stop_rgba(0, 0.9, 0.5, 0.2, 0.25 * I); lit.add_color_stop_rgba(0.25, 1.0, 0.6, 0.28, 0.7 * I); lit.add_color_stop_rgba(1, 0.6, 0.35, 0.15, 0.15 * I)
        cr.set_source(lit); cr.move_to(px + 2, ptop); cr.line_to(px + 6, ptop); cr.line_to(px + 7.5, pfoot); cr.line_to(px + 3, pfoot); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.05, 0.04, 0.03); cr.set_line_width(6); cr.move_to(px - 4, 574); cr.line_to(LANT[0] + 14, 572); cr.stroke()
    cr.set_line_width(1.4); cr.move_to(LANT[0], 574); cr.line_to(LANT[0], 594); cr.stroke()
    cr.set_source_rgb(0.07, 0.055, 0.045); cr.rectangle(LANT[0] - 10, 600, 20, 30); cr.fill()
    cr.set_source_rgb(0.06, 0.045, 0.035); cr.set_line_width(2.2)
    cr.rectangle(LANT[0] - 11, 599, 22, 32); cr.stroke(); cr.move_to(LANT[0], 599); cr.line_to(LANT[0], 631); cr.stroke()
    cr.move_to(LANT[0] - 13, 599); cr.line_to(LANT[0], 590); cr.line_to(LANT[0] + 13, 599); cr.close_path(); cr.fill()
    cr.rectangle(LANT[0] - 12, 631, 24, 4); cr.fill()


def grass_params():
    r = np.random.default_rng(17); n = 34000
    ry = HZ + 2 + (H - HZ + 40) * r.random(n) ** 0.85
    rx = r.uniform(-60, W + 60, n)
    o = np.argsort(ry); ry, rx = ry[o], rx[o]
    tt = np.minimum(1.0, (ry - HZ) / (H - HZ))
    cxp = 985 + 330 * tt ** 1.8; hwp = 5 + 210 * tt ** 1.35
    keep = ~((np.abs(rx - cxp) < hwp * 0.85) & (r.random(n) < 0.93))
    L = (6 + 175 * tt ** 1.7) * r.uniform(0.55, 1.2, n)
    lean = 0.14 + 0.12 * np.sin(rx * 0.004 + ry * 0.011) + r.normal(0, 0.09, n)
    cf = r.uniform(0.55, 1.15, n) * np.where(r.random(n) < 0.25, 0.55, 1.0)
    head = (tt > 0.22) & (r.random(n) < 0.45)
    return [a[keep] for a in (ry, rx, tt, L, lean, cf, head)]


GP = grass_params()
STRAW = np.array([0.40, 0.34, 0.20])


def draw_grass_stroke(cr, i, I):
    ry, rx, tt, L, lean, cf, head = GP
    y0, x0, t, l, ln = float(ry[i]), float(rx[i]), float(tt[i]), float(L[i]), float(lean[i])
    xt, yt = x0 + l * math.sin(ln), y0 - l * math.cos(ln)
    xm, ym = x0 + l * 0.5 * math.sin(ln * 0.6), y0 - l * 0.5 * math.cos(ln * 0.6)
    Igr = 1.7 / (1 + (math.hypot(xm - LFOOT[0], (y0 - LFOOT[1]) * 2.3) / 175) ** 2)
    Ia = 1.0 / (1 + (math.hypot(xt - LANT[0], yt - LANT[1]) / 240) ** 2)
    c = STRAW * float(cf[i]) * (AMB + WARM * (0.55 * Igr + 0.55 * Ia) * I)
    cr.set_source_rgb(*mixfog(c, y0, x0, 0.85, I))
    cr.set_line_width(0.5 + 2.7 * t ** 1.2)
    cr.move_to(x0, y0); cr.curve_to(xm, ym, xm, ym, xt, yt); cr.stroke()
    if head[i]:
        cr.save(); cr.translate(xt, yt); cr.rotate(ln); cr.scale(1.3 + 2.2 * t, 3 + 9 * t)
        cr.arc(0, -0.6, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(*mixfog(c * 1.25, y0, x0, 0.85, I)); cr.fill()


def build_plate(I):
    img = base_plate(I)
    surf = to_surf(img); cr = ctx(surf)
    occ = {}
    for key, (fx, fy, fh) in (('A', FIG_A), ('B', FIG_B)):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH); occ[key] = (s, ctx(s), fx, fy, fh)
    events = [(690.0, lambda: scarecrow(cr, 1500, 690, 96, I)), (846.0, lambda: post(cr, I))]
    ei = 0
    for i in range(len(GP[0])):
        y0, x0 = float(GP[0][i]), float(GP[1][i])
        while ei < len(events) and y0 > events[ei][0]:
            events[ei][1](); ei += 1
        draw_grass_stroke(cr, i, I)
        for s, c2, fx, fy, fh in occ.values():
            if y0 > fy and abs(x0 - fx) < 0.45 * fh: draw_grass_stroke(c2, i, I)
    while ei < len(events): events[ei][1](); ei += 1
    img = from_surf(surf)
    occl = {k: from_surf(v[0], alpha=True) for k, v in occ.items()}
    return img, occl


def paint_params(guide):
    blur = cv2.GaussianBlur(guide, (0, 0), 1.6 * S)
    l2 = cv2.GaussianBlur(cv2.cvtColor(blur, cv2.COLOR_RGB2GRAY), (0, 0), 3 * S)
    gx = cv2.Sobel(l2, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(l2, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy) * S
    r = np.random.default_rng(123); n = 170000
    x = r.uniform(0, PW, n); y = r.uniform(0, PH, n); xi, yi = x.astype(int), y.astype(int)
    m = mag[yi, xi]
    ang = np.where(m > 0.004, np.arctan2(gy[yi, xi], gx[yi, xi]) + np.pi / 2,
                   np.where(y / S < HZ, 0.0, -np.pi / 2 + 0.15) + r.normal(0, 0.25, n))
    e = np.minimum(1.0, m * 40)
    Lh = (4 + 14 * (1 - e)) * r.uniform(0.7, 1.3, n) * S
    Wh = Lh * r.uniform(0.28, 0.45, n)
    jit = 1 + r.normal(0, 0.05, (n, 3))
    return x, y, xi, yi, ang, Lh, Wh, jit


def paint(img, P):
    x, y, xi, yi, ang, Lh, Wh, jit = P
    blur = cv2.GaussianBlur(img, (0, 0), 1.6 * S)
    col = blur[yi, xi] * jit
    surf = to_surf(img); cr = cairo.Context(surf)
    for i in range(len(x)):
        cr.save(); cr.translate(x[i], y[i]); cr.rotate(ang[i]); cr.scale(Lh[i], Wh[i]); cr.arc(0, 0, 1, 0, 6.2832); cr.restore()
        c = col[i]; cr.set_source_rgba(float(c[0]), float(c[1]), float(c[2]), 0.55); cr.fill()
    out = from_surf(surf)
    return out * (0.93 + 0.1 * fbm(PH, PW, 40, 3, 41, gain=0.6))[..., None]


# ------------------------------------------------------------------ figure (a cel, drawn per frame)
def _cr(P, n=8):
    P = [np.array(p, float) for p in P]; out = []
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else 2 * P[0] - P[1]; p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else 2 * P[-1] - P[-2]
        for j in range(n):
            u = j / n
            out.append(0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    out.append(P[-1]); return out


def figure(cr, fx, fy, h, tilt, I, fogk, rimk):
    """Local units: x right, y up from the feet, in figure heights."""
    P = lambda x, y, dx=0.0: (fx + x * h + dx, fy - y * h)
    head = P(-0.05 + tilt * 0.10, 0.935 - abs(tilt) * 0.02)

    def body(dx, src):
        cr.set_source(src)
        torso = [(-0.035, 0.845), (-0.075, 0.815), (-0.112, 0.792), (-0.100, 0.715), (-0.058, 0.600), (-0.050, 0.540), (-0.058, 0.495),
                 (0.048, 0.495), (0.040, 0.540), (0.034, 0.600), (0.068, 0.715), (0.078, 0.790), (0.045, 0.815), (0.012, 0.845)]
        pts = _cr(torso + [torso[0]], 6)
        cr.move_to(*P(*pts[0], dx))
        for p in pts[1:]: cr.line_to(*P(p[0], p[1], dx))
        cr.close_path(); cr.fill()
        def limb(pp, w0, w1):
            q = _cr(pp, 10); m = len(q)
            for i in range(m - 1):
                cr.set_line_width((w0 + (w1 - w0) * i / (m - 1)) * h)
                cr.move_to(*P(q[i][0], q[i][1], dx)); cr.line_to(*P(q[i + 1][0], q[i + 1][1], dx)); cr.stroke()
        limb([(-0.012, 0.83), (-0.03 + tilt * 0.05, 0.89), (-0.05 + tilt * 0.10, 0.915)], 0.018, 0.014)
        for s in (-1, 1):
            limb([(s * 0.026 - 0.006, 0.50), (s * 0.032 - 0.004, 0.27), (s * 0.036, 0.0)], 0.028, 0.016)
            cr.arc(*P(s * 0.032 - 0.004, 0.27, dx), 0.016 * h, 0, 6.2832); cr.fill()
        limb([(-0.108, 0.785), (-0.142, 0.56), (-0.128, 0.22)], 0.024, 0.013)
        limb([(0.074, 0.785), (0.108, 0.56), (0.098, 0.20)], 0.024, 0.013)
        for (wx, wy) in ((-0.128, 0.22), (0.098, 0.20)):
            for j in (-1, 0, 1):
                limb([(wx, wy), (wx + j * 0.012, wy - 0.04), (wx + j * 0.022, wy - 0.075 + abs(j) * 0.012)], 0.008, 0.004)
        hx, hy = head[0] + dx, head[1]
        cr.save(); cr.translate(hx, hy); cr.rotate(-0.10 + tilt); cr.scale(0.040 * h, 0.056 * h)
        cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()

    rim = np.clip(np.array([0.42, 0.24, 0.11]) * I * rimk * 0.8 + np.array([0.03, 0.035, 0.05]), 0, 1)
    body(-0.0075 * h, cairo.SolidPattern(*[float(v) for v in rim]))
    body(0.0, vgrad(fy - h, fy, fx, (0.012, 0.012, 0.016), fogk, I))
    return head


def roi_paint(sub, seed):
    h, w = sub.shape[:2]
    blur = cv2.GaussianBlur(sub, (0, 0), 1.2)
    l2 = cv2.GaussianBlur(cv2.cvtColor(blur, cv2.COLOR_RGB2GRAY), (0, 0), 2)
    gx = cv2.Sobel(l2, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(l2, cv2.CV_32F, 0, 1, ksize=3)
    r = np.random.default_rng(seed); n = (h * w) // 50
    x = r.uniform(8, w - 8, n); y = r.uniform(8, h - 8, n); xi, yi = x.astype(int), y.astype(int)
    m = np.hypot(gx, gy)[yi, xi]
    ang = np.arctan2(gy[yi, xi], gx[yi, xi]) + np.pi / 2
    e = np.minimum(1.0, m * 30)
    Lh = (3 + 10 * (1 - e)) * r.uniform(0.7, 1.3, n); Wh = Lh * r.uniform(0.3, 0.45, n)
    col = blur[yi, xi] * (1 + r.normal(0, 0.04, (n, 3)))
    surf = to_surf(sub); cr = cairo.Context(surf)
    for i in range(n):
        cr.save(); cr.translate(x[i], y[i]); cr.rotate(ang[i]); cr.scale(Lh[i], Wh[i]); cr.arc(0, 0, 1, 0, 6.2832); cr.restore()
        c = col[i]; cr.set_source_rgba(float(c[0]), float(c[1]), float(c[2]), 0.5); cr.fill()
    return from_surf(surf)


# ------------------------------------------------------------------ timing
def lantern(f):
    if DARK0 <= f < DARK1: return 0.0
    b = 0.93 + 0.05 * math.sin(f * 0.9) + 0.04 * math.sin(f * 2.3 + 1) + 0.06 * (rnd(f * 7.0) - 0.5)
    if 84 <= f < DARK0: b *= [1, .6, .95, .3, .8, .15, .7, .5, .1, .4, .05, 0][f - 84]
    if DARK1 <= f < 120: b *= [.2, 0, .5, .15, .8, .95][f - DARK1]
    return max(0.0, b)


def tilt_at(f):
    if f < DARK0: return 0.0 if f < 60 else (-0.05 if f < 64 else (-0.10 if f < 68 else -0.15))   # on fours
    return 0.0 if f < 148 else (0.06 if f < 152 else 0.12)


# ------------------------------------------------------------------ setup (run once, shared by forked workers)
ST = {}


def setup():
    t = time.time()
    litI, occL = build_plate(1.0); ambI, occA = build_plate(0.0)
    P = paint_params(litI)
    ST['lit'], ST['amb'] = paint(litI, P), paint(ambI, P)
    ST['occL'], ST['occA'] = occL, occA
    dl = np.hypot(Xd - LANT[0], Yd - (LANT[1] + 2))
    ST['glow'] = (WARM * (0.95 * np.exp(-dl / 14) + 0.32 * np.exp(-dl / 60) + 0.10 * np.exp(-dl / 210))[..., None]).astype(np.float32)
    ST['flame'] = np.exp(-(((Xd - LANT[0]) / 3.2) ** 2 + ((Yd - 616) / 6.5) ** 2)).astype(np.float32)[..., None]
    gm = ((np.abs(Xd - LANT[0]) < 10) & (Yd > 600) & (Yd < 630)).astype(np.float32)
    ST['glass'] = cv2.GaussianBlur(gm, (0, 0), 0.8)[..., None]
    postm = ss(16, 9, np.abs(Xd - 560)) * ss(860, 845, Yd)
    ST['amp'] = (1.6 * S * ss(640, 1080, Yd) * (1 - postm)).astype(np.float32)
    ST['phase'] = (Xd * 0.006 + Yd * 0.012).astype(np.float32)
    ST['fogtex'] = fbm(PH, PW + 600, 2, 5, 51, aspect=0.3)
    ST['band'] = ((0.7 * np.exp(-((Yd - 615) / 50) ** 2) + 0.25 * np.exp(-((Yd - 700) / 80) ** 2))).astype(np.float32)
    ST['scat'] = (WARM * (0.5 * np.exp(-np.hypot(Xd - LANT[0], Yd - LANT[1]) / 260))[..., None]).astype(np.float32)
    yo, xo = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.hypot((xo - W / 2) / (W / 2), (yo - H / 2) / (H / 2))
    ST['vig'] = (1 - 0.45 * ss(0.55, 1.45, rr)).astype(np.float32)[..., None]
    print('setup %.0fs' % (time.time() - t), file=sys.stderr)


def add_spot(img, xd, yd, sig, col, amp):
    xp, yp, sp = xd * S, yd * S, sig * S
    r = int(sp * 5) + 2; x0, x1 = int(xp) - r, int(xp) + r; y0, y1 = int(yp) - r, int(yp) + r
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-((xx - xp) ** 2 + (yy - yp) ** 2) / (2 * sp * sp))
    img[y0:y1, x0:x1] += np.array(col, np.float32) * (amp * g)[..., None]


def frame(f):
    if f >= CUT:
        out = np.full((H, W, 3), 0.012, np.float32)
    else:
        I = lantern(f); t = f / FPS
        img = ST['amb'] + (ST['lit'] - ST['amb']) * I
        # wind in the grass
        dx = ST['amp'] * (0.7 * np.sin(2 * np.pi * 0.3 * t + ST['phase']) + 0.3 * np.sin(2 * np.pi * 0.7 * t + 1.7 * ST['phase']))
        img = cv2.remap(img, Xp + dx, Yp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # the figure, then the grass in front of it, then a painted pass over that patch
        key, (fx, fy, fh) = ('A', FIG_A) if f < DARK0 else ('B', FIG_B)
        x0, x1 = int((fx - 0.4 * fh) * S), int((fx + 0.4 * fh) * S)
        y0, y1 = int((fy - 1.06 * fh) * S), min(PH, int((fy + 0.14 * fh) * S))
        sub = np.ascontiguousarray(img[y0:y1, x0:x1])
        s = to_surf(sub); cr = ctx(s, x0, y0)
        head = figure(cr, fx, fy, fh, tilt_at(f), I, 0.22 if key == 'A' else 0.15, 0.9 if key == 'A' else 1.3)
        sub = from_surf(s)
        (lc, la), (ac, aa) = ST['occL'][key], ST['occA'][key]
        oc = ac[y0:y1, x0:x1] + (lc[y0:y1, x0:x1] - ac[y0:y1, x0:x1]) * I
        oa = aa[y0:y1, x0:x1][..., None]
        sub = oc + sub * (1 - oa)
        img[y0:y1, x0:x1] = roi_paint(sub, 900 + (0 if key == 'A' else 1))
        # drifting fog in front
        sh = int(f * 1.5 * S)
        a = (0.16 * ST['band'] * ss(0.4, 0.9, ST['fogtex'][:, sh:sh + PW]))[..., None]
        img = img * (1 - a) + (FOGC + ST['scat'] * I) * a
        # lantern glass, flame, glow
        gI = min(I, 1.1)
        img = img * (1 - ST['glass'] * gI) + np.array([1.0, 0.72, 0.38], np.float32) * ST['glass'] * gI
        img += ST['glow'] * gI + np.array([1.0, 0.93, 0.75], np.float32) * ST['flame'] * gI
        # lantern out: the world drops away, only the eyes stay
        if DARK0 <= f < DARK1:
            img = img * (0.45 if f < DARK0 + 2 else 0.16)
        # eyes: they catch the lantern, and in the dark they are the only thing left
        if f < DARK0 or f >= EYES_IN_DARK:
            k = fh / 205.0; amp = 0.35 + 0.85 * gI
            if DARK0 <= f < DARK1: amp = 0.5 * ss(EYES_IN_DARK, EYES_IN_DARK + 5, f)
            for ex in (-3.0 * k, 2.6 * k):
                add_spot(img, head[0] + ex, head[1] - 1.5 * k, 0.75 * k, (1.0, 0.85, 0.6), 1.1 * amp)
                add_spot(img, head[0] + ex, head[1] - 1.5 * k, 2.6 * k, (1.0, 0.85, 0.6), 0.07 * amp)
        # camera: slow creep toward the field, a little gate weave
        u = f / N; z = 1.0 + 0.12 * (u * u * (3 - 2 * u) * 0.35 + u * 0.65)
        cdx, cdy = 960 + 30 * u, 540 + 55 * u
        wx, wy = (rnd(f * 3.1) - 0.5) * 0.7, (rnd(f * 5.3) - 0.5) * 0.7
        M = np.array([[z / S, 0, 960 - cdx * z + wx], [0, z / S, 540 - cdy * z + wy]], np.float32)
        out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # film finish
        lum = cv2.cvtColor(np.clip(out, 0, 4), cv2.COLOR_RGB2GRAY)
        b = cv2.resize(np.clip((lum - 0.5) / 0.5, 0, 2), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        out += cv2.resize(cv2.GaussianBlur(b, (0, 0), 4), (W, H))[..., None] * np.array([0.33, 0.12, 0.05], np.float32)
        out = out / (1 + 0.35 * out)
        g = out.mean(axis=2, keepdims=True); out = g + (out - g) * 0.85
        out = out * np.array([0.97, 1.0, 1.04], np.float32) + np.array([0.0, 0.004, 0.012], np.float32)
        out *= ST['vig'] * (1 + 0.014 * (rnd(f * 2.7) - 0.5))
    gr = cv2.GaussianBlur(np.random.default_rng(1000 + f).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0)
    lum = out.mean(axis=2)
    out = out + (gr * (0.018 + 0.022 * (1 - np.clip(lum * 2.5, 0, 1))))[..., None]
    out = np.clip(out, 0, 1) ** (1 / 1.05)
    u8 = (out * 255 + 0.5).astype(np.uint8)
    if f < CUT and rnd(f * 11.3) > 0.86:   # a fleck of dust now and then
        cv2.circle(u8, (int(rnd(f * 1.7) * W), int(rnd(f * 2.9) * H)), 1 + int(rnd(f * 4.1) * 3), (200, 196, 188), -1, cv2.LINE_AA)
    return f, u8


# ------------------------------------------------------------------ sound
def sound(path):
    sr = 48000; n = int(N / FPS * sr); t = np.arange(n) / sr; r = np.random.default_rng(5)
    def band(lo, hi, seed):
        x = sosfilt(butter(2, [lo, hi], btype='band', fs=sr, output='sos'), np.random.default_rng(seed).normal(0, 1, n))
        return x / np.abs(x).max()
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * t + 1) * np.sin(2 * np.pi * 0.07 * t + 0.4)
    windL, windR = band(150, 900, 1) * gust, band(150, 900, 2) * gust
    wh = band(1500, 2200, 3) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.21 * t))
    drone = 0.5 * np.sin(2 * np.pi * 55 * t) + 0.35 * np.sin(2 * np.pi * 55.6 * t) + 0.2 * np.sin(2 * np.pi * 82.4 * t + 0.3)
    after = ss(DARK1 / FPS, DARK1 / FPS + 0.05, t)
    drone = drone * ss(0, 2.5, t) * (1 + 0.6 * after) + after * 0.35 * np.sin(2 * np.pi * 58.3 * t) * np.exp(-(t - DARK1 / FPS).clip(0) / 3)
    # silence before the scare
    duck = 1 - 0.9 * ss(3.85, 4.0, t) * (1 - ss(DARK1 / FPS - 0.02, DARK1 / FPS, t))
    # lantern crackle: denser while it sputters
    crack = np.zeros(n)
    for fr in range(N):
        if DARK0 <= fr < DARK1: continue
        rate = 30 if (84 <= fr < DARK0 or DARK1 <= fr < 120) else 5
        for _ in range(r.poisson(rate / FPS)):
            i = int((fr + r.random()) / FPS * sr); L = int(sr * 0.004)
            if i + L < n: crack[i:i + L] += r.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 4)) * r.uniform(0.3, 1)
    crack = sosfilt(butter(2, 1800, btype='high', fs=sr, output='sos'), crack)
    # relight: a soft whump of flame and a low thud
    t1 = DARK1 / FPS; tt = (t - t1).clip(0); on = (t >= t1)
    whump = sosfilt(butter(2, 400, btype='low', fs=sr, output='sos'), r.normal(0, 1, n)) * on * np.exp(-tt / 0.09)
    whump /= np.abs(whump).max() + 1e-9
    thud = on * np.sin(2 * np.pi * (48 * tt - 12 * tt * tt)) * np.exp(-tt / 0.35)
    mono = 0.12 * drone + 0.05 * wh * duck + 0.16 * crack / (np.abs(crack).max() + 1e-9) + 0.25 * whump + 0.55 * thud
    L = mono + 0.25 * windL * duck; R = mono + 0.25 * windR * duck
    mix = np.stack([L, R], 1)
    mix *= 1 - ss(CUT / FPS - 0.005, CUT / FPS, t)[:, None]      # hard cut with the picture
    mix = mix / np.abs(mix).max() * 0.7
    wavfile.write(path, sr, (mix * 32767).astype(np.int16))


if __name__ == '__main__':
    setup()
    os.makedirs('qa', exist_ok=True)
    if sys.argv[1] == 'stills':
        for fr in map(int, sys.argv[2:]):
            t = time.time(); _, im = frame(fr)
            cv2.imwrite(f'qa/f{fr:03d}.jpg', im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
            print(fr, '%.2fs' % (time.time() - t), file=sys.stderr)
    else:
        sound('testshot.wav'); t = time.time()
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-i', 'testshot.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p',
                              '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'testshot.mp4'], stdin=subprocess.PIPE)
        with Pool(2) as pool:
            for f, im in pool.imap(frame, range(N), chunksize=2): p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait(); print('render %.0fs' % (time.time() - t), file=sys.stderr)
