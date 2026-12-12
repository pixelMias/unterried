"""Die Gestalt („Der Lange“) als Cel – Bibel, Abschnitt „Die Gestalt“. Nur die Gestalt-Lane ändert dieses Modul.

    from engine import gestalt
    img = gestalt.draw(img, cam, pos, pose='stehen', f=f, light=[gestalt.lamp((x, y, 1.5))])

- etwa 2,8 m (aufrecht), sehr dünn, nach vorn gebeugt, Arme bis unter die Knie, lange Finger,
  kleiner Kopf auf zu langem Hals, knotige Gelenke wie trockenes Holz. Kein Anzug, kein Gesicht.
- Posen: 'stehen', 'neigen', 'greifen', 'halb' (halb verdeckt). `amount` blendet von 'stehen' in die Pose;
  bei 'neigen' bewegt sich zuerst nur der Kopf (amount 0–0,5), dann folgt der Körper (0,5–1).
- Zeichnungen wechseln auf Vierern: Das Linienzittern hängt an f // 4. Wer die Gestalt bewegt,
  quantisiert `amount` selbst mit `fours(f)`.
- Darstellung: Fläche #0d0c12 (vom Licht kaum merklich aufgehellt), ein harter Schatten auf der lichtabgewandten
  Seite, Randlicht von der stärksten Lichtquelle, Augenpunkte, die dieses Licht spiegeln, Schlagschatten
  auf dem Boden bei Punktlicht.

Licht: Liste von Dicts. Punktlicht {'pos': (x, y, z), 'col': '#ffb458', 'i': 1.0, 'r0': 2.2},
Richtungslicht {'dir': (x, y, z) zur Lichtquelle hin, 'col': '#c9cfdc', 'i': .35}. Hilfen: lamp(), moon().
"""
import math
import numpy as np
import cairo
from . import W, H
from .paint import rgb, f32
from .ink import Cel, spl, ribbon, over_roi

FILL = rgb('#0d0c12')
SHADE = rgb('#08070c')                 # harter Schatten: dunkler, aber nie reines Schwarz
FOG = rgb('#363b45')
HEIGHT = 2.8                           # aufrecht; gebeugt reicht der Kopf bis ca. 2,6 m

# ------------------------------------------------------------------ Posen (u nach vorn/Beugeseite, v nach oben, Meter)
_STEHEN = dict(          # Geier-Umriss: runder Buckel, Hals wächst dick vorn aus dem Buckel, Kopf hängt unter Schulterhöhe
    hip=(0.0, 1.30), knee_a=(.05, .80), knee_b=(.16, .84), foot_a=(-.07, 0.0), foot_b=(.13, 0.0),
    chest=(.17, 1.78), hump=(.06, 2.30), neck0=(.21, 2.20), neck1=(.52, 2.17), head=(.63, 2.12), roll=-.22,
    sh_a=(.0, 2.08), sh_b=(.19, 2.02),
    elb_a=(-.06, 1.52), wri_a=(-.08, .62), fin_a=(-math.pi / 2 - .12, .12),
    elb_b=(.27, 1.46), wri_b=(.36, .56), fin_b=(-math.pi / 2 + .12, .14),
    torso=((-.06, 1.27), (-.1, 1.6), (-.1, 1.95), (-.07, 2.17), (-.01, 2.27), (.07, 2.31), (.15, 2.29),
           (.23, 2.26), (.27, 2.13), (.23, 2.0), (.2, 1.82), (.12, 1.56), (.06, 1.28)),
)
UPPER = ('chest', 'hump', 'neck0', 'neck1', 'head', 'sh_a', 'sh_b')
POSES = ('stehen', 'neigen', 'greifen', 'halb')


def _rot(pt, c, a):
    d = np.subtract(pt, c); ca, sa = math.cos(a), math.sin(a)
    return (c[0] + d[0] * ca - d[1] * sa, c[1] + d[0] * sa + d[1] * ca)


def _bend(p, a, head_drop=0.0, head_roll=0.0):
    """Oberkörper um die Hüfte nach vorn beugen (a in rad); die Arme hängen danach wieder lotrecht."""
    q = dict(p); hip = p['hip']
    for k in UPPER:
        q[k] = _rot(p[k], hip, -a)
    q['torso'] = tuple(_rot(t, hip, -a) for t in p['torso'])
    for sd in 'ab':                                   # Arme schwingen halb mit und knicken im Ellbogen ein
        e = np.subtract(p['elb_' + sd], p['sh_' + sd]); w_ = np.subtract(p['wri_' + sd], p['elb_' + sd])
        e = _rot(e, (0, 0), -a * .2); w_ = _rot(w_, (0, 0), -a * .6)
        q['elb_' + sd] = tuple(np.add(q['sh_' + sd], e)); q['wri_' + sd] = tuple(np.add(q['elb_' + sd], w_))
        if q['wri_' + sd][1] < .55:                   # Hände nie bis zum Boden: Unterarm weiter nach vorn
            lw = np.linalg.norm(w_); dz = .55 - q['elb_' + sd][1]
            dx = math.sqrt(max(lw * lw - dz * dz, 0))
            q['wri_' + sd] = (q['elb_' + sd][0] + dx, .55)
        q['fin_' + sd] = (p['fin_' + sd][0] + a * 1.4, p['fin_' + sd][1] * .8)   # Finger krümmen sich nach innen
    q['neck1'] = tuple(np.add(q['neck1'], (0, -head_drop * .5)))
    q['head'] = tuple(np.add(q['head'], (0, -head_drop)))
    q['roll'] = p['roll'] - a * .5 + head_roll
    return q


def _lerp(p, q, t):
    out = {}
    for k in p:
        if k == 'torso':
            out[k] = tuple(tuple(np.add(a, np.subtract(b, a) * t)) for a, b in zip(p[k], q[k]))
        elif np.isscalar(p[k]):
            out[k] = p[k] + (q[k] - p[k]) * t
        else:
            out[k] = tuple(np.add(p[k], np.subtract(q[k], p[k]) * t))
    return out


def pose_points(pose='stehen', amount=1.0):
    """Gelenkpunkte einer Pose in Metern (u vorn, v oben). amount blendet von 'stehen' in die Pose."""
    a = float(np.clip(amount, 0, 1))
    S = _STEHEN
    if pose == 'stehen':
        return dict(S)
    if pose == 'neigen':                       # erst der Kopf (0–0,5), dann der Rumpf (0,5–1)
        kopf = _bend(S, 0.0, head_drop=.24, head_roll=-.7)
        voll = _bend(S, .55, head_drop=.3, head_roll=-.7)
        return _lerp(S, kopf, min(1, 2 * a)) if a <= .5 else _lerp(kopf, voll, 2 * a - 1)
    if pose == 'greifen':
        q = _bend(S, .3, head_drop=.05)
        sh = np.asarray(q['sh_b'])
        q['elb_b'] = tuple(sh + (.3, -.42)); q['wri_b'] = tuple(sh + (.62, -.95)); q['fin_b'] = (-.65, .28)
        return _lerp(S, q, a)
    if pose in ('halb', 'halb verdeckt'):      # lehnt sich hinter der Deckung hervor
        q = _bend(S, .18, head_drop=-.02, head_roll=-.3)
        q['neck1'] = tuple(np.add(q['neck1'], (.08, 0))); q['head'] = tuple(np.add(q['head'], (.1, 0)))
        return _lerp(S, q, a)
    raise ValueError(f'unbekannte Pose {pose!r}; erlaubt: {POSES}')


def fours(f):
    """Frame auf Vierer quantisiert: die Gestalt bewegt sich in einem anderen Rhythmus als die Welt."""
    return (int(f) // 4) * 4


# ------------------------------------------------------------------ Licht
def lamp(pos, col='#ffb458', i=1.0, r0=2.2):
    return {'pos': tuple(pos), 'col': col, 'i': i, 'r0': r0}


def moon(direction=(.6, .9, .8), col='#c9cfdc', i=.35):
    return {'dir': tuple(direction), 'col': col, 'i': i}


def _light_at(L, P):
    """-> (Farbe*Stärke am Punkt P, Richtung zur Quelle als Weltvektor)"""
    col = rgb(L['col']) if isinstance(L['col'], str) else np.asarray(L['col'], f32)
    if 'pos' in L:
        d = np.asarray(L['pos'], float) - P
        r = np.linalg.norm(d)
        return col * L.get('i', 1.0) / (1 + (r / L.get('r0', 2.2)) ** 2), d / max(r, 1e-6)
    d = np.asarray(L['dir'], float)
    return col * L.get('i', .35), d / np.linalg.norm(d)


# ------------------------------------------------------------------ Geometrie
def _head_poly(c, roll):
    """Schädel im Profil (x nach vorn): Hinterkopf, Stirn, angedeuteter Kiefer, etwa 0,2 × 0,15 m."""
    pts = np.array([(-.115, .005), (-.1, .05), (-.06, .08), (-.02, .088), (.05, .072), (.095, .035), (.108, -.002),
                    (.07, -.02), (.09, -.045), (.045, -.075), (.0, -.06), (-.03, -.035), (-.08, -.04), (-.105, -.02)])
    cr, sr = math.cos(roll), math.sin(roll)
    return np.c_[c[0] + pts[:, 0] * cr - pts[:, 1] * sr, c[1] + pts[:, 0] * sr + pts[:, 1] * cr]


STRAW = rgb('#6b5e3e')


def _parts(p):
    """Körperteile in (u, v): Rumpf (Fläche), Glieder [(Punkte, Breite m, Verjüngung, Art, Breitenfunktion)], Kopf, Knoten.
    Art: 'glied', 'finger', 'stroh'. Stroh liegt hinter der Fläche und bricht nur den Umriss."""
    U = lambda k: np.asarray(p[k], float)
    hip, n0 = U('hip'), U('neck0')
    torso = [np.asarray(t, float) for t in p['torso']]
    limbs = [
        ([hip + (-.04, 0), U('knee_a'), U('foot_a')], .062, (.0, .25), 'glied', None),
        ([hip + (.05, 0), U('knee_b'), U('foot_b')], .066, (.0, .25), 'glied', None),
        ([n0 + (-.03, .0), (n0 + U('neck1')) / 2 + (0, .05), U('neck1'), U('head') + (-.05, .0)], .12, (.0, .0), 'glied',
         lambda t: 1 - .62 * np.clip(t * 1.4, 0, 1) ** .7),                     # dick an der Wurzel
        ([U('sh_a'), U('elb_a'), U('wri_a')], .034, (.02, .6), 'glied', None),
        ([U('sh_b'), U('elb_b'), U('wri_b')], .038, (.02, .6), 'glied', None),
        ([U('foot_a') + (-.02, .03), U('foot_a') + (.09, .0)], .04, (.0, .7), 'glied', None),
        ([U('foot_b') + (-.02, .03), U('foot_b') + (.1, .0)], .042, (.0, .7), 'glied', None),
    ]
    for side in ('a', 'b'):
        w = U('wri_' + side); a0, spread = p['fin_' + side]
        ln = .26 if side == 'b' else .22
        for k in range(4):
            a = a0 + (k - 1.5) * spread / 1.5
            mid = w + np.array([math.cos(a), math.sin(a)]) * ln * .5 + (.008 * (k - 1.5), 0)
            tip = w + np.array([math.cos(a + .06), math.sin(a + .06)]) * ln * (.85 + .1 * (k % 2))
            limbs.append(([w, mid, tip], .016, (.0, .7), 'finger', None))
    # Strohbüschel: gebündelt, hängend, an Halsansatz, Buckel, Hüfte, Ellbogen, über den Handgelenken
    rf = np.random.default_rng(23)
    tufts = [(n0 + (-.02, -.06), 7, .24, -1.75), (U('hump') + (-.06, -.04), 6, .26, -1.95), (hip + (-.07, .03), 6, .3, -1.7),
             (hip + (.07, .02), 5, .26, -1.45), (U('elb_a') + (-.02, 0), 4, .22, -1.75), (U('elb_b') + (.02, 0), 4, .24, -1.4),
             (U('wri_a') + (0, .14), 4, .16, -1.75), (U('wri_b') + (0, .14), 4, .16, -1.4)]
    for a_, n, ln, ang in tufts:
        for j in range(n):
            a = ang + rf.normal(0, .18)
            L = ln * rf.uniform(.6, 1.15)
            a0 = a_ + rf.normal(0, .01, 2)
            mid = a0 + np.array([math.cos(a), math.sin(a)]) * L * .5
            tip = a0 + np.array([math.cos(a + rf.normal(0, .15)), math.sin(a)]) * L - (0, .02)
            limbs.append(([a0, mid, tip], .013, (.0, .8), 'stroh', None))
    knots = [(U('knee_a'), .05), (U('knee_b'), .04), (U('elb_a'), .025), (U('elb_b'), .029)]
    return torso, limbs, _head_poly(U('head'), p['roll']), knots


class _Proj:
    """(u, v) im Körpermaß -> Bildpunkte, über die Kamera in Metern."""

    def __init__(self, cam, pos, lean):
        self.cam, self.pos = cam, np.asarray(pos, float)
        fwd = cam.R[2].copy(); fwd[2] = 0
        n = np.linalg.norm(fwd)
        fwd = fwd / n if n > 1e-6 else np.array([0, 1., 0])
        self.right = np.array([fwd[1], -fwd[0], 0.]) * (1 if lean >= 0 else -1)
        self.up = np.array([0, 0, 1.])

    def world(self, uv):
        uv = np.asarray(uv, float)
        return self.pos + uv[..., :1] * self.right + uv[..., 1:2] * self.up

    def __call__(self, uv):
        return self.cam.project(self.world(uv))[0]

    def scale(self, uv=(0, 1.4)):
        return float(self.cam.scale(self.world(np.asarray(uv, float))))


# ------------------------------------------------------------------ Cel
def cel(cam, pos, pose='stehen', f=0, light=None, *, amount=1.0, lean=-1, fog=0.0, fog_col=FOG, clip_u=None,
        eyes=True, shadow=True, seed=0):
    """Die Gestalt als Cel. -> dict(rgba, ox, oy, shadow=(alpha, ox, oy) | None, eyes=[(x, y, r, rgb)]).

    lean:   -1 beugt sich im Bild nach links, +1 nach rechts.
    fog:    Anteil Nebel, Zahl oder (unten, oben).
    clip_u: nur bei 'halb': alles hinter dieser u-Linie (Meter, Rückseite) bleibt verdeckt; Standard 0,24
            (sichtbar bleiben Kopf, Hals, der vordere Arm und ein Streifen Buckel).
    eyes:   False, wenn sie abgewandt steht oder die Augen nicht zu sehen sein sollen.
    """
    light = light or []
    p = pose_points(pose, amount)
    torso, limbs, head, knots = _parts(p)
    pr = _Proj(cam, pos, lean)
    s = pr.scale()
    draw_n = fours(f) // 4
    rj = np.random.default_rng(1000 * seed + 7919 * draw_n + 17)
    jit = lambda P: pr(P) + rj.normal(0, .35, (len(P), 2))          # Zittern pro Zeichnung (auf Vierern)

    # stärkste Quelle bestimmt Randlicht, Schattenseite und Augen
    chest_w = pr.world(np.asarray(p['chest']))
    lit = [(_light_at(L, chest_w), L) for L in light]
    lit.sort(key=lambda t: -float(np.sum(t[0][0])))
    fill = FILL.copy()
    rim_col, rim_dir = None, np.array([-1.0, 0.0])
    for (c, _), _L in lit:
        fill = fill + c * .03
    L0 = None
    if lit:
        (c0, d0), L0 = lit[0]
        dc = cam.R @ d0
        v = np.array([dc[0], dc[1]]); nv = np.linalg.norm(v)
        rim_dir = v / nv if nv > 1e-6 else rim_dir
        rim_col = np.clip(c0 * .75, 0, .8)
    fill = np.clip(fill, 0, 1)
    fog_lo, fog_hi = (fog, fog) if np.isscalar(fog) else fog

    # Bildpunkte
    T = jit(spl(torso, closed=True))
    LB = [(jit(spl(P, n=8)), max(1.1, w * s), tp, kind, pr.world(np.asarray(P[len(P) // 2])), wf) for P, w, tp, kind, wf in limbs]
    HD = jit(spl(head, closed=True))
    KN = [(pr(np.asarray(c)[None])[0], max(.9, r * s)) for c, r in knots]
    allp = np.vstack([T, HD] + [q for q, *_ in LB])
    m = int(6 + .1 * s)
    x0, y0 = np.floor(allp.min(0)).astype(int) - m
    x1, y1 = np.ceil(allp.max(0)).astype(int) + m
    if x1 < 0 or y1 < 0 or x0 > W or y0 > H:
        return dict(rgba=None, ox=0, oy=0, shadow=None, eyes=[])
    c = Cel(x1 - x0, y1 - y0, x0, y0)

    if pose in ('halb', 'halb verdeckt'):             # nur die vordere Hälfte schaut hinter der Deckung hervor
        cu = .24 if clip_u is None else clip_u
        a_, b_ = pr(np.array([[cu, -1.0]])), pr(np.array([[cu, 4.0]]))
        side = np.sign(pr(np.array([[cu + 1, 1.4]]))[0, 0] - pr(np.array([[cu, 1.4]]))[0, 0])
        big = 4000 * side
        c.clip([a_[0], b_[0], b_[0] + (big, 0), a_[0] + (big, 0)])

    straw = fill * .55 + STRAW * .45
    rr = np.random.default_rng(seed + 5 + 13 * draw_n)
    brk = rr.uniform(.45, 1.0, len(LB) + 2)                 # Randlicht gebrochen, nicht überall gleich

    def rim_at(P):
        if rim_col is None: return None
        c_, _ = _light_at(L0, P)
        return np.clip(c_ * .75, 0, .8)

    def silhouette(dx, col, rim=False):
        sh = np.array([dx[0], dx[1]])
        if not rim:                                   # Stroh zuerst: liegt hinter der Fläche, bricht nur den Umriss
            for i, (P, w, tp, kind, Pw, wf) in enumerate(LB):
                if kind == 'stroh':
                    c.line(P + sh, w=w, col=straw, taper=tp, press=.3, seed=seed * 31 + i + draw_n * 101, tremor=.25, tmin=.3)
        if rim:
            k = rim_at(pr.world(np.asarray(p['chest'])))
            if k is not None: c.fill(T + sh, k * brk[-1])
        else:
            c.fill(T + sh, col); c.fill(HD + sh, col)
        for i, (P, w, tp, kind, Pw, wf) in enumerate(LB):
            if kind == 'stroh': continue
            Q = P
            if rim:                                   # Randlicht nur auf einem Stück des Glieds: gebrochen
                n_ = len(P); i0 = int(n_ * rr.uniform(0, .35)); i1 = int(n_ * rr.uniform(.6, 1.0))
                Q = P[i0:max(i1, i0 + 3)]
            cc = (rim_at(Pw) * brk[i]) if rim else col
            if rim:
                c.line(Q + sh, w=w * .8, col=cc, taper=(.35, .35), press=.3, seed=seed * 31 + i + draw_n * 101, tremor=.25,
                       tmin=.05, wfun=wf)
            else:
                c.line(Q + sh, w=w, col=cc, taper=tp, press=.3, seed=seed * 31 + i + draw_n * 101, tremor=.25, tmin=.3, wfun=wf)
        for j, (q, r) in enumerate(KN):
            cc = rim_at(pr.world(np.asarray(p[('knee_a', 'knee_b', 'elb_a', 'elb_b')[j]]))) if rim else col
            c.ctx.save(); c.ctx.translate(*(q + sh)); c.ctx.scale(r, r * 1.25)
            c.ctx.arc(0, 0, 1, 0, 2 * math.pi); c.ctx.restore()
            c._src(cc, 1.0); c.ctx.fill()

    c.group()
    if rim_col is not None:
        off = rim_dir * float(np.clip(.008 * s, .6, 1.8))
        silhouette(off, None, rim=True)
    silhouette((0, 0), fill)
    # harter Schatten: lichtabgewandte Hälfte, gerade Kante parallel zur Körperachse
    if rim_col is not None:
        tor = np.asarray(p['torso'], float)
        axis = np.vstack([p['foot_a'], p['hip'], (tor[2] + tor[10]) / 2, (tor[4] + tor[8]) / 2 + (0, .02), tor[6] + (.0, .03)]) + (.03, 0)
        edge = pr(spl(axis, n=6))
        edge = edge - rim_dir * .012 * s
        nrm = -rim_dir * 3000
        ext0, ext1 = edge[0] + (edge[0] - edge[1]) * 40, edge[-1] + (edge[-1] - edge[-2]) * 40
        sh_poly = np.vstack([[ext0], edge, [ext1], [ext1 + nrm], [ext0 + nrm]])
        c.ctx.save(); c.ctx.set_operator(cairo.OPERATOR_ATOP); c.fill(sh_poly, SHADE); c.ctx.restore()
    # Nebel: Verlauf von unten nach oben, nur über der Figur
    if fog_lo > 0 or fog_hi > 0:
        g0, g1 = pr(np.array([[0, 0.0]]))[0], pr(np.array([[0, HEIGHT]]))[0]
        grd = cairo.LinearGradient(g0[0], g0[1], g1[0], g1[1])
        fc = [float(v) for v in (rgb(fog_col) if isinstance(fog_col, str) else fog_col)]
        grd.add_color_stop_rgba(0, *fc, float(fog_lo)); grd.add_color_stop_rgba(1, *fc, float(fog_hi))
        c.ctx.save(); c.ctx.set_operator(cairo.OPERATOR_ATOP); c.ctx.set_source(grd); c.ctx.paint(); c.ctx.restore()
    c.ungroup()
    if pose in ('halb', 'halb verdeckt'):
        c.unclip()
    rgba = c.rgba()

    # Augen: zwei Punkte vorn am Kopf, spiegeln die stärkste Quelle
    ev = []
    fwd_s = pr(np.array([[1.0, 1.4]]))[0] - pr(np.array([[0.0, 1.4]]))[0]
    faces_light = lit and float(np.dot(fwd_s / max(np.linalg.norm(fwd_s), 1e-6), rim_dir)) > -.25
    if eyes and faces_light:
        hc = np.asarray(p['head'], float); roll = p['roll']
        cr, sr = math.cos(roll), math.sin(roll)
        pts = [hc + (cr * du - sr * dv, sr * du + cr * dv) for du, dv in ((.05, .02), (.078, .016))]
        e = pr(np.asarray(pts))
        sep = np.linalg.norm(e[1] - e[0])
        if sep < 2.2:                                   # in der Ferne mindestens auflösbar getrennt
            mid, dv = (e[0] + e[1]) / 2, (e[1] - e[0]) / max(sep, 1e-6)
            e = np.stack([mid - dv * 1.1, mid + dv * 1.1])
        (c0, _), _L = lit[0]
        k = float(np.clip(np.max(c0) * 1.2, .05, .4)) * (1 - .7 * max(fog_lo, fog_hi))
        col = np.clip(c0 / max(np.max(c0), 1e-6), 0, 1) * .6 + .4
        r = float(np.clip(.004 * s, .45, 1.1))
        ev = [(float(q[0]), float(q[1]), r, col * k) for q in e]

    sh = _cast_shadow(cam, pr, p, light, s, seed, draw_n) if shadow else None
    return dict(rgba=rgba, ox=int(x0), oy=int(y0), shadow=sh, eyes=ev)


def _cast_shadow(cam, pr, p, light, s, seed, draw_n):
    """Schlagschatten auf den Boden (z = 0) von der stärksten Punktlichtquelle."""
    pts = [L for L in light if 'pos' in L and L['pos'][2] > .2]
    if not pts:
        return None
    pts.sort(key=lambda L: -float(np.sum(_light_at(L, pr.pos)[0])))
    L = np.asarray(pts[0]['pos'], float)
    k = float(np.clip(np.sum(_light_at(pts[0], pr.pos)[0]) * 2.0, 0, .6))
    if k < .03:
        return None
    torso, limbs, head, knots = _parts(p)

    # Die Gestalt ist größer als jede Laterne; mit der echten Höhe liefe ihr Schatten ins Unendliche.
    # Gerechnet wird mit einer Lichthöhe knapp über dem Kopf: lang, aber endlich.
    Le = L.copy(); Le[2] = max(L[2], 1.25 * HEIGHT)

    def ground(uv):
        P = pr.world(np.asarray(uv, float))
        t = Le[2] / np.maximum(Le[2] - P[:, 2], 1e-3)
        g = Le + (P - Le) * t[:, None]
        g[:, 2] = 0
        return cam.project(g)[0]

    polys = [ground(spl(torso, closed=True)), ground(spl(head, closed=True))]
    # Glieder als Umriss im Körpermaß (in cm gerechnet, weil ribbon in Pixelschritten abtastet), dann auf den Boden
    for P, w, tp, kind, wf in limbs:
        if kind == 'stroh':
            continue
        Q = ribbon(spl(np.asarray(P, float), n=6) * 100, w * 100, taper=tp, press=0, tremor=0, tmin=.3, wfun=wf)
        if Q is not None:
            polys.append(ground(Q / 100))
    allp = np.vstack(polys)
    if not np.isfinite(allp).all():
        return None
    x0, y0 = np.floor(allp.min(0)).astype(int) - 4
    x1, y1 = np.ceil(allp.max(0)).astype(int) + 4
    x0, y0 = max(x0, -50), max(y0, -50); x1, y1 = min(x1, W + 50), min(y1, H + 50)
    if x1 <= x0 or y1 <= y0:
        return None
    c = Cel(x1 - x0, y1 - y0, x0, y0)
    rj = np.random.default_rng(seed + 7919 * draw_n)
    for P in polys:
        c.fill(P + rj.normal(0, .3, P.shape), (1, 1, 1))
    a = c.rgba()[..., 3] * k
    return a, int(x0), int(y0)


def draw(img, cam, pos, pose='stehen', f=0, light=None, **kw):
    """Bibel-Schnittstelle: Gestalt in img (float32 H×W×3) zeichnen und img zurückgeben.
    Weitere Parameter wie bei cel(); 'halb' bzw. 'halb verdeckt' für die verdeckte Pose."""
    r = cel(cam, pos, pose, f, light, **kw)
    if r['shadow'] is not None:
        a, ox, oy = r['shadow']
        h, w = a.shape
        X0, Y0, X1, Y1 = max(0, ox), max(0, oy), min(W, ox + w), min(H, oy + h)
        if X1 > X0 and Y1 > Y0:
            aa = a[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox, None]
            reg = img[Y0:Y1, X0:X1]
            img[Y0:Y1, X0:X1] = reg * (1 - aa) + reg * rgb('#141826') * 2.2 * aa * .35
    if r['rgba'] is not None:
        over_roi(img, r['rgba'], r['ox'], r['oy'])
    for ex, ey, rad, col in r['eyes']:
        x0, y0 = int(ex) - 5, int(ey) - 5
        if 0 <= x0 and 0 <= y0 and x0 + 11 <= W and y0 + 11 <= H:
            yy, xx = np.mgrid[y0:y0 + 11, x0:x0 + 11].astype(f32)
            g = np.exp(-((xx - ex) ** 2 + (yy - ey) ** 2) / (2 * rad * rad))
            img[y0:y0 + 11, x0:x0 + 11] += g[..., None] * np.asarray(col, f32)
    return img
