"""e01_s04 · Tafel 2 · 6,0 s. „It is left for him.“ Wie Tafel 1, eine Zeile, tiefer gesetzt.
Ton: Wind fällt bei f96 weg, Stille bis zum Schnitt."""
import importlib.util, os
from tools.shot import Shot as Base

_spec = importlib.util.spec_from_file_location('e01_welt', os.path.join(os.path.dirname(__file__), 'welt.py'))
welt = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(welt)

TEXT = ['It is left for him.']


class Shot(Base):
    id = 'e01_s04'; n = 144
    finish = dict(grain=.03, hal=0, vig=.40)
    qa_crops = [(960, 600), (820, 600), (1600, 900)]

    def setup(self):
        welt.papier()

    def frame(self, f):
        return welt.tafel(TEXT, f, cy=600, seed=2)

    def ton(self, sr=48000):
        return welt.ausschnitt(welt.ton_akt0(), self.id), sr
