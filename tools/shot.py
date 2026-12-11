"""Gemeinsame Basis für Shot-Dateien und Werkzeuge (Bibel: Shot-Schnittstelle).

Eine Shot-Datei folgen/eNN/sNN.py definiert eine Klasse `Shot`:

    from tools.shot import Shot as Base, plate

    class Shot(Base):
        id = 'e01_s03'; n = 240
        finish = dict(grain=.03, hal=.25, vig=.35)
        qa_crops = [(960, 540), (400, 700), (1500, 300)]   # optional, Mittelpunkte der 1:1-Ausschnitte
        def setup(self):
            self.sky = plate(self.id, 'himmel', 'v1', lambda: male_himmel())
        def frame(self, f):
            return self.sky.copy()                          # float32 (1080, 1920, 3), Display-RGB

Die Werkzeuge laden Shots über `load()`, rufen `setup()` einmal pro Prozess auf
und `render()` für jeden Frame: frame(f) -> Prüfung -> Film-Finish -> uint8.
"""
import os, sys, time, hashlib, importlib.util, zlib

# Ein Thread pro Prozess: parallel wird über Frames gerendert. Muss vor numba/cv2 gesetzt sein.
for _v in ('OMP_NUM_THREADS', 'NUMBA_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')

import numpy as np
import cv2
cv2.setNumThreads(1)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from engine import W, H, FPS            # noqa: E402
from engine import comp                 # noqa: E402

CACHE = os.path.join(ROOT, 'cache')
QA = os.path.join(ROOT, 'qa')
OUT = os.path.join(ROOT, 'out')

# Serien-Voreinstellung für das Finish. Bibel: rot-orange Halation um helle Lichter.
# Ein Shot setzt nur, was abweicht; die Kurznamen der Bibel werden auf engine.comp.finish abgebildet.
FINISH_DEFAULTS = dict(halation='#ff9a6a', hal_amt=.25, grain=.03, vig=.35)
FINISH_ALIASES = {'hal': 'hal_amt'}


class Shot:
    id = 'e00_s00'
    n = 24
    finish = dict(grain=.03, hal=.25, vig=.35)
    qa_crops = None

    def setup(self):
        pass

    def frame(self, f):
        raise NotImplementedError


# ------------------------------------------------------------------ Laden
def resolve(spec):
    """'e01_s03', 'folgen/e01/s03.py' oder 'folgen/e01' (alle Shots) -> Liste von Pfaden."""
    p = spec if os.path.isabs(spec) else os.path.join(ROOT, spec)
    if os.path.isdir(p):
        fs = sorted(x for x in os.listdir(p) if x.startswith('s') and x.endswith('.py') and x[1:-3].isdigit())
        if not fs:
            raise SystemExit(f'keine Shot-Dateien in {spec}')
        return [os.path.join(p, x) for x in fs]
    if os.path.isfile(p):
        return [p]
    if '_' in spec and not spec.endswith('.py'):
        ep, sh = spec.split('_', 1)
        q = os.path.join(ROOT, 'folgen', ep, sh + '.py')
        if os.path.isfile(q):
            return [q]
    raise SystemExit(f'Shot nicht gefunden: {spec}')


def load(path):
    """Shot-Datei importieren und Instanz zurückgeben (ohne setup)."""
    name = 'shot_' + hashlib.md5(os.path.abspath(path).encode()).hexdigest()[:10]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    if not hasattr(mod, 'Shot'):
        raise SystemExit(f'{path}: keine Klasse Shot')
    s = mod.Shot()
    if not isinstance(s.n, int) or s.n <= 0:
        raise SystemExit(f'{path}: n muss eine positive Ganzzahl sein')
    s.path = path
    return s


# ------------------------------------------------------------------ Cache
def plate(shot_id, name, version, build):
    """Unbewegte Platte einmal bauen und als float16 .npy in cache/<shot_id>/ ablegen.
    Neuer Inhalt -> neue `version` angeben; alte Versionen derselben Platte werden gelöscht."""
    d = os.path.join(CACHE, shot_id)
    os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, f'{name}@{version}.npy')
    if os.path.exists(fn):
        return np.load(fn).astype(np.float32)
    a = np.asarray(build(), np.float32)
    tmp = fn + f'.{os.getpid()}.tmp'
    with open(tmp, 'wb') as fh:
        np.save(fh, a.astype(np.float16))
    os.replace(tmp, fn)                       # atomar, falls mehrere Prozesse gleichzeitig bauen
    for old in os.listdir(d):
        if old.startswith(name + '@') and old.endswith('.npy') and old != os.path.basename(fn):
            os.remove(os.path.join(d, old))
    return a


# ------------------------------------------------------------------ Rendern
def finish_params(shot):
    p = dict(FINISH_DEFAULTS)
    for k, v in (shot.finish or {}).items():
        p[FINISH_ALIASES.get(k, k)] = v
    return p


def grain_offset(shot_id):
    """Fester Versatz pro Shot, damit Korn und Bildstand nicht in jedem Shot gleich laufen."""
    return zlib.crc32(shot_id.encode()) % 100000


def raw(shot, f):
    """frame(f) aufrufen und das Ergebnis gegen die Schnittstelle prüfen."""
    if not 0 <= f < shot.n:
        raise ValueError(f'{shot.id}: Frame {f} außerhalb 0..{shot.n - 1}')
    img = shot.frame(f)
    if not isinstance(img, np.ndarray) or img.shape != (H, W, 3):
        raise ValueError(f'{shot.id} f{f}: frame() muss ({H}, {W}, 3) liefern, nicht {getattr(img, "shape", type(img))}')
    if img.dtype != np.float32:
        raise ValueError(f'{shot.id} f{f}: frame() muss float32 liefern, nicht {img.dtype}')
    if not np.isfinite(img).all():
        raise ValueError(f'{shot.id} f{f}: frame() enthält NaN oder Inf')
    return img


def render(shot, f, finish=True):
    """Fertiger Frame als uint8 RGB (H, W, 3)."""
    img = raw(shot, f)
    g = f + grain_offset(shot.id)
    if finish:
        img = comp.finish(img, g, **finish_params(shot))
    return comp.to8(np.clip(img, 0, 1), g)


def even_frames(n, k):
    """k Frames gleichmäßig über 0..n-1, erster und letzter eingeschlossen."""
    k = max(1, min(k, n))
    return [0] if k == 1 else sorted({round(i * (n - 1) / (k - 1)) for i in range(k)})


def pool_render(path, frames, jobs, finish=True):
    """Frames parallel rendern, in Reihenfolge liefern: (f, uint8, cpu_s).
    Der aufrufende Prozess hat setup() schon einmal ausgeführt, damit der Cache gefüllt ist."""
    jobs = max(1, min(jobs, len(frames)))
    if jobs == 1:
        worker_init(path)
        for f in frames:
            yield worker_frame((f, finish))
        return
    import multiprocessing as mp
    ctx = mp.get_context('fork') if hasattr(os, 'fork') else mp.get_context('spawn')
    with ctx.Pool(jobs, initializer=worker_init, initargs=(path,)) as pool:
        yield from pool.imap(worker_frame, [(f, finish) for f in frames], chunksize=1)


def warm(path):
    """Shot laden und setup() einmal ausführen (füllt den Cache). -> (shot, setup_sekunden)"""
    t = time.time()
    s = load(path)
    s.setup()
    return s, time.time() - t


# Worker-Zustand für multiprocessing (ein geladener Shot pro Prozess)
_W = {}


def worker_init(path):
    s = load(path)
    s.setup()
    _W['shot'] = s


def worker_frame(args):
    f, finish = args
    t = time.process_time()
    a = render(_W['shot'], f, finish)
    return f, a, time.process_time() - t
