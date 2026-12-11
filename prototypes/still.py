"""Folk-horror test still: field at night, lantern on a post, fog, a figure at the field edge.
Pure code: numpy + cairo + OpenCV, fixed seeds, no image assets."""
import math, time, sys
import numpy as np, cv2, cairocffi as cairo

W, H = 1920, 1080
HZ = 605                      # far edge of the field
LANT = (615.0, 615.0)         # lantern glass centre
LFOOT = (615.0, 848.0)        # ground point under the lantern
WARM = np.array([1.0, 0.60, 0.27], np.float32)
AMB = np.array([0.14, 0.16, 0.21], np.float32)   # moonlight
FOGC = np.array([0.21, 0.23, 0.27], np.float32)
rng = np.random.default_rng(7)
t0 = time.time()

def fbm(h, w, base, octv, seed, aspect=1.0, gain=0.5):
    r = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octv):
        gh = max(2, int(base * 2 ** o)); gw = max(2, int(base * 2 ** o * w / h * aspect))
        acc += amp * cv2.resize(r.random((gh, gw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= gain
    return acc / tot

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

Y, X = np.mgrid[0:H, 0:W].astype(np.float32)

# ---------- sky ----------
t = np.clip(Y / HZ, 0, 1) ** 1.5
img = (np.array([0.04, 0.05, 0.08]) * (1 - t)[..., None] + np.array([0.13, 0.145, 0.18]) * t[..., None]).astype(np.float32)
M = (1460.0, 190.0)
dm = np.hypot(X - M[0], Y - M[1])
cl = fbm(H, W, 3, 6, 11, aspect=0.33)
cov = ss(0.42, 0.68, cl)
thick = ss(0.55, 0.85, cl)
cloudcol = np.array([0.045, 0.05, 0.065]) + np.array([0.42, 0.44, 0.47]) * (np.exp(-dm / 430) * 0.85 * (1 - thick))[..., None]
img = img * (1 - 0.88 * cov[..., None]) + cloudcol * (0.88 * cov[..., None])
moon = (ss(36, 31, dm) * 0.72)[..., None] * np.array([0.88, 0.9, 0.86])
glow = (np.exp(-dm / 120) * 0.22 + np.exp(-dm / 45) * 0.25)[..., None] * np.array([0.7, 0.75, 0.8])
img += (moon + glow) * (1 - 0.75 * cov[..., None])

# ---------- treeline ----------
xs = np.arange(W, dtype=np.float32)
ridge = 18 + 30 * cv2.resize(np.random.default_rng(3).random((1, 14)).astype(np.float32), (W, 1), interpolation=cv2.INTER_CUBIC)[0]
trees = np.zeros(W, np.float32)
for _ in range(260):
    xc = rng.uniform(-40, W + 40); w = rng.uniform(10, 30); h = rng.uniform(25, 85)
    trees = np.maximum(trees, h * np.clip(1 - np.abs(xs - xc) / w, 0, 1) ** 1.15)
top = HZ - 8 - np.maximum(ridge, trees)
tmask = (Y >= top[None, :]) & (Y <= HZ + 2)
treecol = np.array([0.03, 0.036, 0.048])
img[tmask] = treecol

# ---------- ground ----------
g = Y > HZ
tg = np.clip((Y - HZ) / (H - HZ), 0, 1)
tex = 0.7 + 0.6 * fbm(H, W, 6, 5, 21, aspect=0.25)
cx = 985 + 330 * tg ** 1.8
hw = 5 + 210 * tg ** 1.35
pth = ss(1.0, 0.75, np.abs(X - cx) / np.maximum(hw, 1))
alb = (np.array([0.30, 0.26, 0.18]) * (1 - pth)[..., None] + np.array([0.46, 0.41, 0.34]) * pth[..., None]) * tex[..., None]
dl = np.hypot(X - LFOOT[0], (Y - LFOOT[1]) * 2.3) / 175
Ig = 1.7 / (1 + dl ** 2)
ground = alb * (AMB + WARM * Ig[..., None])
far = ss(0.0, 0.25, tg)[..., None]
ground = ground * far + np.array([0.075, 0.08, 0.09]) * (1 - far)
img[g] = ground[g]

# ---------- fog (behind everything that stands on the field) ----------
fn = 0.25 + 1.1 * fbm(H, W, 2, 5, 31, aspect=0.3)
def fog_at(y, x):
    f = 0.8 * math.exp(-((y - 608) / 62) ** 2) + 0.3 * math.exp(-((y - 720) / 110) ** 2)
    return min(0.95, f * float(fn[int(min(H - 1, max(0, y))), int(min(W - 1, max(0, x)))]))
F = (0.8 * np.exp(-((Y - 608) / 62) ** 2) + 0.3 * np.exp(-((Y - 720) / 110) ** 2)) * fn
F *= ss(450, 545, Y)
dlant = np.hypot(X - LANT[0], Y - LANT[1])
fogcol = FOGC + WARM * (0.55 * np.exp(-dlant / 260))[..., None]
F = np.clip(F, 0, 0.95)[..., None]
img = img * (1 - F) + fogcol * F

# ---------- cairo helpers ----------
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
def to_surf(a):
    surf.flush()
    buf = np.ndarray((H, surf.get_stride() // 4, 4), np.uint8, buffer=surf.get_data())
    u = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    buf[:, :W, 0] = u[..., 2]; buf[:, :W, 1] = u[..., 1]; buf[:, :W, 2] = u[..., 0]; buf[:, :W, 3] = 255
    surf.mark_dirty()
def from_surf():
    surf.flush()
    buf = np.ndarray((H, surf.get_stride() // 4, 4), np.uint8, buffer=surf.get_data())
    return buf[:, :W, 2::-1].astype(np.float32) / 255

to_surf(img)
cr = cairo.Context(surf)
cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)

def mixfog(c, y, x, k=1.0):
    f = fog_at(y, x) * k
    fc = FOGC + WARM * 0.55 * math.exp(-math.hypot(x - LANT[0], y - LANT[1]) / 260)
    return tuple(float(v) for v in (np.array(c) * (1 - f) + fc * f))

def vgrad(ytop, ybot, x, col, fk=1.0):
    gr = cairo.LinearGradient(0, ytop, 0, ybot)
    for i in range(6):
        y = ytop + (ybot - ytop) * i / 5
        gr.add_color_stop_rgb(i / 5, *mixfog(col, y, x, fk))
    return gr

def scarecrow(x, y, h):
    col = (0.035, 0.038, 0.046)
    cr.set_source(vgrad(y - h, y, x, col, 0.5))
    cr.set_line_width(h * 0.035); cr.move_to(x, y); cr.line_to(x, y - h * 0.9); cr.stroke()
    cr.set_line_width(h * 0.03); cr.move_to(x - h * 0.32, y - h * 0.7); cr.line_to(x + h * 0.3, y - h * 0.72); cr.stroke()
    cr.move_to(x - h * 0.3, y - h * 0.72); cr.line_to(x + h * 0.28, y - h * 0.74)
    cr.line_to(x + h * 0.2, y - h * 0.42); cr.line_to(x + h * 0.06, y - h * 0.5); cr.line_to(x - h * 0.05, y - h * 0.38)
    cr.line_to(x - h * 0.18, y - h * 0.47); cr.line_to(x - h * 0.27, y - h * 0.55); cr.close_path(); cr.fill()
    cr.arc(x + 1, y - h * 0.84, h * 0.075, 0, 2 * math.pi); cr.fill()
    cr.move_to(x - h * 0.13, y - h * 0.88); cr.line_to(x + 1, y - h * 1.02); cr.line_to(x + h * 0.14, y - h * 0.88); cr.close_path(); cr.fill()

FIG = {}
def figure(fx, fy, h):
    sh = (fx - 7, fy - 0.80 * h); hip = (fx - 2, fy - 0.50 * h); head = (fx - 10, fy - 0.935 * h)
    FIG['head'] = head
    def body(dx, colsrc, extra=0.0):
        cr.set_source(colsrc)
        cr.set_line_width(5.2 + extra)
        for s in (-1, 1):   # legs
            cr.move_to(hip[0] + s * 4 + dx, hip[1]); cr.curve_to(hip[0] + s * 5 + dx, fy - 0.3 * h, fx + s * 6 + dx, fy - 0.2 * h, fx + s * 6 + dx, fy); cr.stroke()
        cr.move_to(sh[0] - 18 + dx, sh[1] + 2); cr.curve_to(sh[0] - 8 + dx, sh[1] - 4, sh[0] + 8 + dx, sh[1] - 4, sh[0] + 18 + dx, sh[1] + 3)
        cr.line_to(hip[0] + 9 + dx, hip[1]); cr.line_to(hip[0] - 9 + dx, hip[1]); cr.close_path(); cr.fill()
        cr.set_line_width(4.5 + extra); cr.move_to(sh[0] + dx, sh[1]); cr.line_to(head[0] + 1 + dx, head[1] + 9); cr.stroke()
        for s in (-1, 1):   # arms reaching below the knees, long fingers
            hx, hy = sh[0] + s * 25 + dx, fy - 0.2 * h
            cr.set_line_width(4.4 + extra); cr.move_to(sh[0] + s * 16 + dx, sh[1] + 2)
            cr.curve_to(sh[0] + s * 26 + dx, sh[1] + 0.18 * h, hx + s * 3, fy - 0.42 * h, hx, hy); cr.stroke()
            cr.set_line_width(1.6 + extra)
            for k in (-1, 0, 1):
                cr.move_to(hx, hy); cr.line_to(hx + k * 4 + s * 2, hy + 15 - abs(k) * 3); cr.stroke()
        cr.save(); cr.translate(head[0] + dx, head[1]); cr.rotate(-0.12); cr.scale(8.5 + extra / 2, 11.5 + extra / 2)
        cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore(); cr.fill()
    rim = cairo.SolidPattern(0.5, 0.29, 0.13)
    body(-2.2, rim, 0.6)
    body(0.0, vgrad(fy - h, fy, fx, (0.012, 0.012, 0.016), 0.22))

def post_and_lantern():
    px, ptop, pfoot = 560.0, 553.0, 845.0
    gr = cairo.LinearGradient(0, ptop, 0, pfoot)
    gr.add_color_stop_rgb(0, 0.06, 0.045, 0.035); gr.add_color_stop_rgb(1, 0.035, 0.03, 0.025)
    cr.set_source(gr); cr.move_to(px - 6, ptop); cr.line_to(px + 6, ptop); cr.line_to(px + 7.5, pfoot); cr.line_to(px - 7.5, pfoot); cr.close_path(); cr.fill()
    lit = cairo.LinearGradient(0, ptop, 0, pfoot)
    lit.add_color_stop_rgba(0, 0.9, 0.5, 0.2, 0.25); lit.add_color_stop_rgba(0.25, 1.0, 0.6, 0.28, 0.7); lit.add_color_stop_rgba(1, 0.6, 0.35, 0.15, 0.15)
    cr.set_source(lit); cr.move_to(px + 2, ptop); cr.line_to(px + 6, ptop); cr.line_to(px + 7.5, pfoot); cr.line_to(px + 3, pfoot); cr.close_path(); cr.fill()
    cr.set_source_rgb(0.05, 0.04, 0.03); cr.set_line_width(6); cr.move_to(px - 4, 574); cr.line_to(LANT[0] + 14, 572); cr.stroke()
    cr.set_line_width(1.4); cr.move_to(LANT[0], 574); cr.line_to(LANT[0], 594); cr.stroke()
    cr.set_source_rgb(1.0, 0.72, 0.38); cr.rectangle(LANT[0] - 10, 600, 20, 30); cr.fill()
    cr.set_source_rgb(0.06, 0.045, 0.035); cr.set_line_width(2.2)
    cr.rectangle(LANT[0] - 11, 599, 22, 32); cr.stroke(); cr.move_to(LANT[0], 599); cr.line_to(LANT[0], 631); cr.stroke()
    cr.move_to(LANT[0] - 13, 599); cr.line_to(LANT[0], 590); cr.line_to(LANT[0] + 13, 599); cr.close_path(); cr.fill()
    cr.rectangle(LANT[0] - 12, 631, 24, 4); cr.fill()

# ---------- grass, with the figures and the post inserted at their depth ----------
N = 32000
ry = HZ + 2 + (H - HZ + 40) * rng.random(N) ** 0.85
rx = rng.uniform(-60, W + 60, N)
order = np.argsort(ry)
events = [(690.0, lambda: scarecrow(1500, 690, 96)), (748.0, lambda: figure(1034, 748, 205)), (846.0, post_and_lantern)]
ei = 0
straw = np.array([0.40, 0.34, 0.20])
for i in order:
    y0, x0 = float(ry[i]), float(rx[i])
    while ei < len(events) and y0 > events[ei][0]:
        events[ei][1](); ei += 1
    tt = min(1.0, (y0 - HZ) / (H - HZ))
    cxp = 985 + 330 * tt ** 1.8; hwp = 5 + 210 * tt ** 1.35
    if abs(x0 - cxp) < hwp * 0.85 and rng.random() < 0.93: continue
    L = (6 + 175 * tt ** 1.7) * rng.uniform(0.55, 1.2)
    lean = 0.14 + 0.12 * math.sin(x0 * 0.004 + y0 * 0.011) + rng.normal(0, 0.09)
    xt, yt = x0 + L * math.sin(lean), y0 - L * math.cos(lean)
    xm, ym = x0 + L * 0.5 * math.sin(lean * 0.6), y0 - L * 0.5 * math.cos(lean * 0.6)
    Igr = 1.7 / (1 + (math.hypot(xm - LFOOT[0], (y0 - LFOOT[1]) * 2.3) / 175) ** 2)
    Ia = 1.0 / (1 + (math.hypot(xt - LANT[0], yt - LANT[1]) / 240) ** 2)
    il = 0.55 * Igr + 0.55 * Ia
    c = straw * rng.uniform(0.55, 1.15) * (AMB + WARM * il)
    if rng.random() < 0.25: c *= 0.55
    cr.set_source_rgb(*mixfog(c, y0, x0, 0.85))
    cr.set_line_width(0.5 + 2.7 * tt ** 1.2)
    cr.move_to(x0, y0); cr.curve_to(xm, ym, xm, ym, xt, yt); cr.stroke()
    if tt > 0.22 and rng.random() < 0.45:
        cr.save(); cr.translate(xt, yt); cr.rotate(lean); cr.scale(1.3 + 2.2 * tt, 3 + 9 * tt)
        cr.arc(0, -0.6, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgb(*mixfog(c * 1.25, y0, x0, 0.85)); cr.fill()
while ei < len(events):
    events[ei][1](); ei += 1
img = from_surf()
print('grass', round(time.time() - t0, 1), file=sys.stderr)

# ---------- gouache pass: oriented dabs sampled from the picture ----------
blur = cv2.GaussianBlur(img, (0, 0), 1.6)
lum = cv2.cvtColor(blur, cv2.COLOR_RGB2GRAY)
l2 = cv2.GaussianBlur(lum, (0, 0), 3)
gx = cv2.Sobel(l2, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(l2, cv2.CV_32F, 0, 1, ksize=3)
mag = np.hypot(gx, gy)
ND = 170000
dx_ = rng.uniform(0, W, ND); dy_ = rng.uniform(0, H, ND)
for i in range(ND):
    x, y = dx_[i], dy_[i]; xi, yi = int(x), int(y)
    m = float(mag[yi, xi])
    if m > 0.004:
        ang = math.atan2(gy[yi, xi], gx[yi, xi]) + math.pi / 2
    else:
        ang = (0.0 if y < HZ else -math.pi / 2 + 0.15) + rng.normal(0, 0.25)
    e = min(1.0, m * 40)
    Lh = (4 + 14 * (1 - e)) * rng.uniform(0.7, 1.3); Wh = Lh * rng.uniform(0.28, 0.45)
    c = blur[yi, xi] * (1 + rng.normal(0, 0.05, 3))
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(Lh, Wh); cr.arc(0, 0, 1, 0, 6.2832); cr.restore()
    cr.set_source_rgba(float(c[0]), float(c[1]), float(c[2]), 0.55); cr.fill()
img = from_surf()
print('paint', round(time.time() - t0, 1), file=sys.stderr)

# paper tooth
img *= (0.93 + 0.1 * fbm(H, W, 40, 3, 41, gain=0.6))[..., None]

# ---------- light that sits on top of the paint ----------
dl = np.hypot(X - LANT[0], Y - (LANT[1] + 2))
img += WARM * (0.95 * np.exp(-dl / 14) + 0.32 * np.exp(-dl / 60) + 0.10 * np.exp(-dl / 210))[..., None]
fl = np.exp(-(((X - LANT[0]) / 3.2) ** 2 + ((Y - 616) / 6.5) ** 2))
img += np.array([1.0, 0.93, 0.75]) * fl[..., None]
hx, hy = FIG['head']
for ex in (hx - 3.0, hx + 2.6):
    d2 = (X - ex) ** 2 + (Y - (hy - 1.2)) ** 2
    img += np.array([1.0, 0.85, 0.6]) * (1.1 * np.exp(-d2 / 1.6) + 0.08 * np.exp(-d2 / 18))[..., None]

# ---------- film finish ----------
lum = cv2.cvtColor(np.clip(img, 0, 4), cv2.COLOR_RGB2GRAY)
b = np.clip((lum - 0.5) / 0.5, 0, 2)
img += cv2.GaussianBlur(b, (0, 0), 16)[..., None] * np.array([0.55, 0.2, 0.08]) * 0.6
img = img / (1 + 0.35 * img)                      # soft shoulder
grey = img.mean(axis=2, keepdims=True)
img = grey + (img - grey) * 0.85
img = img * np.array([0.97, 1.0, 1.04]) + np.array([0.0, 0.004, 0.012])
r = np.hypot((X - W / 2) / (W / 2), (Y - H / 2) / (H / 2))
img *= (1 - 0.45 * ss(0.55, 1.45, r))[..., None]
gr = np.random.default_rng(99).normal(0, 1, (H, W)).astype(np.float32)
gr = cv2.GaussianBlur(gr, (0, 0), 1.0)
lum = img.mean(axis=2)
img += (gr * (0.018 + 0.022 * (1 - np.clip(lum * 2.5, 0, 1))))[..., None]
img = np.clip(img, 0, 1) ** (1 / 1.05)

out = (img[..., ::-1] * 255 + 0.5).astype(np.uint8)
cv2.imwrite('feld_bei_nacht.png', out)
cv2.imwrite('feld_bei_nacht.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 92])
print('done', round(time.time() - t0, 1), file=sys.stderr)
