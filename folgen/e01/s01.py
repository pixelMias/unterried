"""e01_s01 · Schwarz · 3,0 s. Nur Korn. Ton: Wind blendet aus der Stille ein, f40 ein einzelner Sensenhieb, sehr fern."""
import importlib.util, os
from tools.shot import Shot as Base

_spec = importlib.util.spec_from_file_location('e01_welt', os.path.join(os.path.dirname(__file__), 'welt.py'))
welt = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(welt)


class Shot(Base):
    id = 'e01_s01'; n = 72
    finish = dict(grain=.03, hal=0, vig=0)

    def setup(self):
        self.img = welt.schwarz()

    def frame(self, f):
        return self.img

    def ton(self, sr=48000):
        return welt.ausschnitt(welt.ton_akt0(), self.id), sr
