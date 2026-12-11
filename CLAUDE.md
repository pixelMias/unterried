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
| `folgen/` | Shots je Folge (`folgen/e01/s01.py` …), noch leer |
| `tools/` | still, sheet, render, master, noch leer |
| `refs/` | gemeinfreie Referenzbilder für den Kritiker |

## Regeln

- Ein Frame ist eine reine Funktion seiner Nummer; alle Seeds sind fest.
- Engine-Dateien nur in der Engine-Lane ändern. Fehler darin umgehen und melden.
- Renders, Caches und Prüfbilder (`out/`, `cache/`, `qa/`, `*.mp4`, `*.wav`) gehören nicht ins Repo.
- Kein Shot ist fertig, bevor er die Prüfschleife der Bibel durchlaufen hat.

## Nächste Schritte

1. `tools/` anlegen: `still.py`, `sheet.py`, `render.py` nach der Shot-Schnittstelle der Bibel.
2. Das Standbild aus `prototypes/still.py` mit `engine.paint` (Borstenstriche, `repaint`) neu malen, bis es die Prüfschleife besteht.
3. Die Gestalt als eigenes Modul `engine/gestalt.py` mit Posenblatt, als Cel mit `engine.ink`.
4. Den Testshot als `folgen/e00/s01.py` auf Engine und Shot-Schnittstelle umziehen.
