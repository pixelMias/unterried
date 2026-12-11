# Unterried – Horror-Serie aus Code

Eine Folk-Horror-Serie, deren Bilder, Animation und Ton vollständig aus Code entstehen: verblasste Gouache, gefilmt wie 16 mm.

**Lies zuerst `docs/BIBEL.md`.** Sie ist der Vertrag für jede Sitzung und jede Lane: Look, Farbskript, die Gestalt, Verbotsliste, Shot-Schnittstelle, Prüfschleife. Bei Widerspruch gilt die Bibel.

## Umgebung

pycairo und numba kommen am zuverlässigsten aus conda-forge (auch unter Windows):

```bash
micromamba create -y -p .mm/env -c conda-forge python=3.12 numpy opencv pycairo cairocffi scipy pillow numba ffmpeg pysoundfile
```

Danach alles mit `.mm/env/bin/python` (Windows: `.mm\env\python.exe`) aus dem Repo-Wurzelordner starten.

## Was wo liegt

| Pfad | Inhalt |
|---|---|
| `docs/BIBEL.md` | Serien-Bibel |
| `engine/` | Mal-Engine (`paint`), Tusche-Cels (`ink`, `brush`), metrische Kamera (`cam`), Compositing und Film-Finish (`comp`). Aus „The Last Page“ übernommen, siehe `THIRD_PARTY.md` |
| `audio/` | Synthese-Kern (`core`) und Instrumente (`inst`) aus „The Last Page“ |
| `prototypes/` | erste Tests: `still.py` (Standbild Feld bei Nacht), `testshot.py` (7-s-Testshot mit Ton). Eigene einfache Malschicht, noch ohne `engine/` |
| `folgen/` | Shots je Folge (`folgen/e01/s01.py` …). `e00/s00.py` ist der Werkzeugtest, `e00/s02.py` das Standbild „Feld bei Nacht“ mit `engine.paint` (Referenz für Look und Malreihenfolge) |
| `tools/` | `shot.py` (Basisklasse `Shot`, `plate()`-Cache, Finish), `still.py`, `sheet.py`, `render.py`; `master` fehlt noch |
| `refs/` | gemeinfreie Referenzbilder für den Kritiker; `refs/README.md` listet, was noch fehlt |

## Werkzeuge

```bash
python tools/still.py e01_s03              # 6 Standbilder + je drei 1:1-Ausschnitte -> qa/e01_s03/
python tools/sheet.py e01_s03              # Übersicht über den Shot
python tools/sheet.py e01_s03 --strip 96 8 # Bewegungsstreifen mit Differenzen
python tools/sheet.py e01_s03 --check      # Squint-Test, Handy bei halber Helligkeit
python tools/render.py e01_s03 --preview   # Vorschau; ohne --preview nahezu verlustfrei nach out/
```

Shots erben von `tools.shot.Shot` und cachen unbewegte Platten mit `plate(id, name, version, build)`. Das Film-Finish (`engine.comp.finish`) wenden die Werkzeuge an, nicht der Shot; `finish = dict(grain, hal, vig)` steuert es.

## Regeln

- Ein Frame ist eine reine Funktion seiner Nummer; alle Seeds sind fest.
- Engine-Dateien nur in der Engine-Lane ändern. Fehler darin umgehen und melden.
- Renders, Caches und Prüfbilder (`out/`, `cache/`, `qa/`, `*.mp4`, `*.wav`) gehören nicht ins Repo.
- Kein Shot ist fertig, bevor er die Prüfschleife der Bibel durchlaufen hat.

## Nächste Schritte

1. Die Gestalt als eigenes Modul `engine/gestalt.py` mit Posenblatt, als Cel mit `engine.ink`.
2. Den Testshot als `folgen/e00/s01.py` auf Engine und Shot-Schnittstelle umziehen.
3. `tools/master.py`: Shots und Ton zum Master zusammenführen (H.264 1080p24, −14 LUFS).
4. Restliche Referenzbilder nach `refs/` holen (Liste in `refs/README.md`).

## Offen für die Engine-Lane

- Filmkorn in `comp.finish` ist pixelfein und wirkt auf 1:1 digital; Bibel und Kritiker wollen weiches Helligkeitskorn von 1,5–2 px, in den Schatten stärker.
- `comp.finish` kostet allein ca. 0,3 s pro Frame (Halation auf Viertelgröße rechnen?).
- Staub und Kratzer (Bibel: selten) fehlen im Finish noch.
