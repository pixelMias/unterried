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
| `engine/` | Mal-Engine (`paint`), Tusche-Cels (`ink`, `brush`), metrische Kamera (`cam`), Compositing und Film-Finish (`comp`), aus „The Last Page“ übernommen (siehe `THIRD_PARTY.md`). Neu: `gestalt` (die Gestalt als Cel, nur die Gestalt-Lane ändert es), `schrift` (gezeichnete Breitfeder-Schrift für Tafeln und Titel: eigene Buchstabenskelette, Feder als gezogenes Plättchen, trockene Gouache) |
| `audio/` | Synthese-Kern (`core`) und Instrumente (`inst`) aus „The Last Page“; `sfx` mit den Geräuschen der Serie (Wind, Gras, Drone, Laterne, Aufflammen, Glocke, Sense und Wetzen, Schritte und Stroh, Knarren, Zither-Motiv „Garbe“, Raum im Freien, Stille, Schnitt) |
| `prototypes/` | erste Tests: `still.py` (Standbild Feld bei Nacht), `testshot.py` (7-s-Testshot mit Ton). Eigene einfache Malschicht, noch ohne `engine/` |
| `folgen/` | Shots je Folge (`folgen/e01/s01.py` …). `e00/s00.py` ist der Werkzeugtest, `e00/s01.py` der Testshot (Gestalt, Licht aus, Ton), `e00/s02.py` das Standbild „Feld bei Nacht“ mit `engine.paint` (Referenz für Look und Malreihenfolge). `e01/welt.py` hält, was die Shots der Pilotfolge teilen (Zeitplan, durchgehender Ton je Akt, Tafeln); fertig: Akt 0 (s01–s05) |
| `tools/` | `shot.py` (Basisklasse `Shot`, `plate()`-Cache, Finish), `still.py`, `sheet.py`, `render.py`, `ton.py` (Ton eines Shots als Wellenform, Spektrogramm und Lautheit nach `qa/<id>/ton.png`), `posenblatt.py` (Prüfbögen der Gestalt nach `qa/gestalt/`), `geraeusche.py` (Hörmuster aller Geräusche nach `out/geraeusche.mp3`, Prüfbilder nach `qa/geraeusche/`), `master.py` (Folge zum Master) |
| `refs/` | gemeinfreie Referenzbilder für den Kritiker; `refs/README.md` listet, was noch fehlt |

## Werkzeuge

```bash
python tools/still.py e01_s03              # 6 Standbilder + je drei 1:1-Ausschnitte -> qa/e01_s03/
python tools/sheet.py e01_s03              # Übersicht über den Shot
python tools/sheet.py e01_s03 --strip 96 8 # Bewegungsstreifen mit Differenzen
python tools/sheet.py e01_s03 --check      # Squint-Test, Handy bei halber Helligkeit
python tools/render.py e01_s03 --preview   # Vorschau; ohne --preview nahezu verlustfrei nach out/
python tools/ton.py e01_s03                # Ton prüfen: out/e01_s03.wav, qa/e01_s03/ton.png
python tools/geraeusche.py                 # Hörmuster der Geräusche aus audio.sfx, je Muster ein Prüfbild
python tools/master.py folgen/e01          # Master: out/e01_master.mp4, −14 LUFS, Spitzen unter −1 dBTP, Bericht als JSON
python tools/master.py folgen/e01 --1440   # Upload-Fassung für YouTube in 2560×1440 (besserer YouTube-Codec); --crf, --korn siehe --help
```

Ein durchgehender Folgen-Ton (Musik über mehrere Shots) kommt in `folgen/eNN/ton.py` mit `ton(plan) -> (2, n)`; `plan` ist eine Liste von `(id, erster Frame, Anzahl Frames)`. `master.py` mischt ihn über den Ton der Shots.

Die Gestalt kommt immer aus dem Modul, nie selbst gezeichnet:

```python
from engine import gestalt
img = gestalt.draw(img, cam, (x, y, 0), 'neigen', f, [gestalt.lamp((lx, ly, 1.5)), gestalt.moon()],
                   amount=a, lean=-1, fog=(.1, .4))
# Posen: 'stehen', 'neigen' (Kopf zuerst, dann Körper), 'greifen', 'halb' (halb verdeckt, mit clip_u)
# gestalt.cel(...) liefert die Ebene einzeln, z. B. um Halme davor zu malen; gestalt.fours(f) für Bewegung auf Vierern
```

Shots erben von `tools.shot.Shot` und cachen unbewegte Platten mit `plate(id, name, version, build)`. Das Film-Finish (`engine.comp.finish`) wenden die Werkzeuge an, nicht der Shot; `finish = dict(grain, hal, vig)` steuert es. Eine optionale Methode `ton()` liefert `(stereo float (2, n), samplerate)`, gebaut aus `audio.sfx` mit Zeitmarken in Frames (`sfx.fr`, `sfx.length`); `render.py` legt den Ton dann an.

Texttafeln und Titel kommen aus `engine.schrift` (`maske(zeilen, cx, cy, xh, f=f // 3, daten=True)` und `auftragen(...)`), nie aus einem Font.

Ton einer Folge mit absoluten Pegeln bauen, nicht pro Shot normieren (`sfx.mischen` normiert!); Ton, der über Schnitte läuft, einmal pro Akt in `welt.py` erzeugen und pro Shot ausschneiden.

Licht in einem Shot schalten: nie das ganze Bild dimmen. Nur die Anteile der Quelle nehmen (Bodenlicht, Nebelhof, Glas, Glühen), Himmel und Mond bleiben stehen (siehe `e00/s01.py`).

## Regeln

- Ein Frame ist eine reine Funktion seiner Nummer; alle Seeds sind fest.
- Engine-Dateien nur in der Engine-Lane ändern. Fehler darin umgehen und melden.
- Renders, Caches und Prüfbilder (`out/`, `cache/`, `qa/`, `*.mp4`, `*.wav`) gehören nicht ins Repo.
- Kein Shot ist fertig, bevor er die Prüfschleife der Bibel durchlaufen hat.

## Nächste Schritte

1. Die Pilotfolge e01 nach `folgen/e01/SHOTLIST.md`: Akt 0 steht, weiter mit Akt I (s06–s15).
2. Restliche Referenzbilder nach `refs/` holen (Liste in `refs/README.md`).

## Offen für die Engine-Lane

- Filmkorn in `comp.finish` ist pixelfein und wirkt auf 1:1 digital; Bibel und Kritiker wollen weiches Helligkeitskorn von 1,5–2 px, in den Schatten stärker. Pixelfeines Korn frisst außerdem die meiste Bitrate im Master (Kaltstart: 101 MB für 20 s bei CRF 20) und verschmiert bei YouTube; gröberes Korn spart beides.
- `comp.finish` kostet allein ca. 0,3 s pro Frame (Halation auf Viertelgröße rechnen?).
- Staub und Kratzer (Bibel: selten) fehlen im Finish noch.
- GPU-Weg (CuPy, mit Rückfall auf die CPU) für Finish und die Arbeit pro Frame (Remaps, Nebel, Compositing, Rauschen), sobald Shots aus Akt I zum Messen da sind. Rechner: Laptop Core Ultra 7 165H (16 Kerne, nur CPU), Desktop Xeon E5-1650 v4 (6 Kerne) mit RTX 5070. GPU und CPU rechnen nicht bit-genau gleich: einen Shot immer ganz auf einem Rechner rendern. Vorschauen dort über NVENC, Master weiter mit x264.
