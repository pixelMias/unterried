"""e01_s02 · Tafel 1 · 8,0 s. „In Unterried, the last corner of every field is left standing.“
Gezeichnete Schrift in Mondlicht-Grau auf dunklem Papier; Schrift zittert auf Dreiern, Korn läuft.
Ton: Wind, f60/f99/f140 Sense fern im Takt."""
import importlib.util, os
from tools.shot import Shot as Base

_spec = importlib.util.spec_from_file_location('e01_welt', os.path.join(os.path.dirname(__file__), 'welt.py'))
welt = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(welt)

TEXT = ['In Unterried, the last corner', 'of every field is left standing.']


class Shot(Base):
    id = 'e01_s02'; n = 192
    finish = dict(grain=.03, hal=0, vig=.40)
    qa_crops = [(760, 470), (1160, 560), (300, 200)]

    def setup(self):
        welt.papier()

    def frame(self, f):
        return welt.tafel(TEXT, f, cy=500, seed=1)

    def ton(self, sr=48000):
        return welt.ausschnitt(welt.ton_akt0(), self.id), sr
