# Serien-Bibel – Horror-Serie aus Code

Stand: 12.12.2026

## Worum es geht

Eine Folk-Horror-Serie, deren Bilder, Animation und Ton vollständig aus Code entstehen: gemalt wie verblasste Gouache, gefilmt wie altes 16-mm-Material. Diese Bibel ist der Vertrag für alle, die daran arbeiten, auch für Claude Code und seine Agenten.

- **Format:** Langform-Folgen von 6–10 Minuten, fast ohne Dialog erzählt. Sprache Englisch, deutsche Titel und Untertitel, wo es passt.
- **Bild:** 1920×1080, 24 fps.
- **Grundregeln:** keine Bildmodelle, keine Bilddateien, keine Samples, keine Schriften im Bild außer selbst gezeichneten. Jeder Zufallswert hat einen festen Seed; ein Frame ist eine reine Funktion seiner Nummer.
- **Langsamer Horror als Prinzip:** lange Einstellungen, ruhige Kamera, wenig Bewegung. Das wirkt stärker und braucht pro Minute weniger Animation als jedes andere Genre.

## Ton und Welt

Der Schrecken kommt aus einer Welt mit eigenen Regeln, die der Zuschauer nach und nach begreift, aber nie ganz sieht.

- **Schauplatz:** ein abgelegenes Bergdorf, Arbeitsname Unterried. Felder, Waldrand, Kapelle, Heustadel, Bach, ein Hof mit Laterne. Die Zeit bleibt unbestimmt, ungefähr 1970er- bis 1980er-Jahre.
- **Grundgefühl:** Stille, Weite, Kälte. Das Bedrohliche ist geduldig.

**Regeln des Grauens**

1. Das Unheimliche wird nie ganz gezeigt: Silhouette, Ausschnitt, Spiegelung, Spur.
2. Es bewegt sich nicht, wenn man hinsieht. Veränderung passiert zwischen Einstellungen, im Dunkel, hinter dem Licht.
3. Licht bedeutet Sicherheit, und das Licht wird mit jeder Folge weniger.
4. Der Ton kündigt an, das Bild bestätigt spät.
5. Keine Gewalt im Bild, nur ihre Folgen: ein leerer Stuhl, eine offene Tür, Spuren im Schnee.
6. Jede Folge endet mit einem Bild, das die Welt ein Stück verändert zurücklässt.

## Die Gestalt

Eine wiederkehrende Figur, gebaut als eigenes Code-Modul, damit sie in jeder Folge exakt gleich aussieht. Arbeitsname: „Der Lange“.

- **Erscheinung:** etwa 2,8 m groß (aufrecht gemessen), sehr dünn, tief gebückt mit dem Umriss eines Geiers: runder Buckel, darunter die Schulterlinie, der Hals wächst dick vorn aus dem Buckel, der Schädel hängt etwa auf Schulterhöhe. Arme bis unter die Knie, lange Finger, knotige Gelenke wie trockenes Holz. Strohbüschel an Halsansatz, Buckel, Hüfte, Ellbogen und Handgelenken brechen den Umriss. Das Gesicht ist nie erkennbar, nur zwei Augenpunkte, die Licht spiegeln.
- **Festgelegt am 12.12.2026** mit dem Posenblatt aus `tools/posenblatt.py`. Aufrecht erinnerte sie an Slender Man und Siren Head; der gebückte Umriss und das Stroh grenzen sie ab und machen sie mit Vogelscheuchen verwechselbar.
- **Abgrenzung:** kein Anzug, kein weißes Gesicht, keine Tentakel. Die Gestalt darf nicht an Slender Man oder andere bekannte Kreaturen erinnern.
- **Bewegung:** fast nie. Wenn doch, dann zu langsam oder ruckhaft, gezeichnet auf Vierern statt Zweiern, also in einem anderen Rhythmus als der Rest der Welt. Der Kopf neigt sich, bevor der Körper folgt.
- **Darstellung:** als Cel. Fläche fast schwarz, aber nie reines Schwarz (`#0d0c12`), ein harter Schatten, Randlicht von der nächsten Lichtquelle, leichtes Zittern der Linie pro Zeichnung.
- **Zweideutigkeit:** In jeder Folge stehen Vogelscheuchen. Man weiß nie sicher, welche Gestalt eine Vogelscheuche ist.
- **Modul:** `engine/gestalt.py`, `gestalt.draw(img, cam, pos, pose, f, light)` mit festen Posen (stehen, neigen, greifen, halb verdeckt); `gestalt.cel()` liefert die Ebene einzeln. Nur die Gestalt-Lane ändert dieses Modul.

## Farbskript

Die Welt ist kühl und gedämpft; Feuer ist die einzige warme Farbe, und eine einzige falsche Farbe markiert das Grauen.

| Stimmung | Himmel | Land | Licht | Schatten |
| --- | --- | --- | --- | --- |
| Nacht, Grundstimmung | `#0a0d16` → `#1c2230`, Wolken `#6f7686` / `#3a4050` | Feld `#3b3424` / `#1f1c14`, Bäume `#0e1116`, Nebel `#363b45` | Mond `#c9cfdc`, Laterne `#ffb458`, Kern `#fff0c8` | `#141826`, kühl blau |
| Dämmerung, Folgenbeginn | `#2b3550` → `#6b6f86` → `#a08f8a` | Wiese `#5f6a4a` / `#3c4234`, Stein `#7a7680` | tiefe Sonne `#e8b98a` | `#3a3550`, violett |
| Innenraum Hof | – | Holz `#4a3a30` / `#2a2128`, Dunkel `#17141a` | Kerze und Fenster `#ffc46b`, kurzer Abfall | `#1c1826`, nie schwarz |
| Winter | `#3d4458` → `#8a90a0` | Schnee `#c9ccd4` / `#8a90a0` / `#4b5163` | Laterne `#ffb458` | `#5a6280`, blau |
| Das Grauen, höchstens einmal pro Folge | – | – | krankes Grün `#8a9a5b` | – |

- Nie reines Schwarz und nie reines Weiß; Schatten sind immer farbig (blau, violett), nie grau.
- In der Ferne niedriger Kontrast, Nebel hebt die Werte an.
- Kein Neon, kein Teal-Orange-Grading, keine gesättigten Farben außer im Feuer.

## Der Look

Verblasste Gouache auf Papier, gefilmt auf 16 mm: gemalt, nicht gerendert.

- **Hintergründe:** zuerst 3–5 große Wertmassen (Squint-Test), dann Pinselstriche, die der Form folgen: Halme senkrecht, Himmel waagrecht, Nebel in Bändern. Ruhige Flächen bleiben ruhig. Kanten scharf bei Silhouetten gegen Licht, verloren in Nebel und Schatten.
- **Figuren und bewegte Dinge:** als Cels. Flache Farbe, ein harter Schatten, Randlicht, Tuschelinie 1,5–3 px mit Druck und spitzen Enden, leichtes Zittern pro Zeichnung.
- **Licht:** wenige Quellen mit kurzem Abfall. Jede Lichtquelle färbt Boden, Nebel und Figuren; im Nebel streut sie zu einem Hof.
- **Nebel:** in Schichten mit Luft dazwischen, treibt langsam waagrecht.
- **Film-Finish:** Korn (in den Schatten stärker), rot-orange Halation um helle Lichter, weiche Schulter, Vignette, leichtes Bildstandwackeln, selten Staub und Kratzer.
- **Bewegung:** Zeichnungen auf Zweiern und Dreiern, die Gestalt auf Vierern. Kamera auf Einern und langsam, meist Kriechfahrten, kaum Schwenks. Einstellungen dürfen 6–15 s halten. Gras, Nebel und Flammen bewegen sich immer leicht: Die Welt atmet, auch wenn nichts passiert.
- **Schnitt:** harte Schnitte, Schwarzbild als Stilmittel, keine Überblendungen außer „Licht aus“.

## So darf es nicht aussehen

Jedes Bild wird auch gegen diese Liste geprüft.

- 3D- oder CGI-Shading, weiche Verläufe auf Figuren
- Vektorgrafik: gleich dicke Umrisse, perfekte Kreise, Linealgeraden
- Partikelsystem-Look mit gleichmäßig verteilten Punkten
- Jump-Scare-Ästhetik: Fratzen, Blut, lauter Schock
- reines Schwarz als Fläche, abgesoffene Schatten
- digitales Rauschen statt Filmkorn, HDR-Glühsuppe
- Kopien: keine zwei Bäume, Halme, Steine oder Vogelscheuchen gleich
- Teal-Orange-Grading, Neon, gesättigte Farben
- leere Flächen, die unfertig statt ruhig wirken
- Anlehnung an bekannte Kreaturen oder Filme

## Ton

Musik und Geräusche werden wie das Bild vollständig im Code synthetisiert, mit festen Seeds und Zeitmarken pro Shot.

- **Geräusche:** Wind, raschelndes Gras, Schritte, knarrendes Holz, flackernde Laterne, die Glocke der Kapelle.
- **Musik:** sparsam. Tiefe Drones, eine leicht verstimmte Zither oder ein Hackbrett (über Physical Modeling), Streicherflächen, einzelne Glockentöne.
- **Stille als Werkzeug:** Vor dem Schrecken fällt der Ton weg.
- **Erzählstimme:** optional und extern erzeugt, auf Englisch.
- **Mischung:** Master auf –14 LUFS integriert für YouTube, Spitzen unter –1 dBTP.

## Technische Architektur

Die Engine wird einmal gebaut; jede Folge besteht danach aus Shot-Dateien, die sie benutzen. Grundlage ist die Engine von „The Last Page“ (MIT-Lizenz laut Autor): paint, ink, cam, comp und der Audio-Kern werden übernommen und für Nacht und Horror umgebaut. Copyright-Hinweis und Lizenztext des Autors bleiben in THIRD\_PARTY.md erhalten.

```
docs/BIBEL.md          gilt für jede Lane und jede Sitzung

engine/  (einmal gebaut) ──►  folgen/eNN/sNN.py  ◄──►  Prüfschleife (qa/, refs/, Kritiker)
                                     │
                                     ▼
audio/ + ton.py  ──────────────►  Render (out/)  ──►  Master: H.264 1080p24, −14 LUFS
```

Die Shots nutzen die Engine und laufen so lange durch die Prüfschleife, bis sie bestehen; erst dann werden sie gerendert und mit dem Ton zum Master zusammengeführt.

```
serie/
  docs/BIBEL.md        diese Bibel als Markdown
  engine/              paint ink cam comp licht nebel land gestalt props
  folgen/e01/          s01.py s02.py … ton.py
  tools/               still sheet render master
  audio/               core inst sfx
  cache/ out/ qa/ refs/
```

**Shot-Schnittstelle**

```python
class Shot:
    id = 'e01_s03'; n = 240              # Frames, lokal f = 0..n-1
    finish = dict(grain=.03, hal=.25, vig=.35)
    def setup(self): ...                 # unbewegte Platten einmal malen, als float16 .npy in cache/ mit Versionsschlüssel
    def frame(self, f): ...              # -> float32 (1080, 1920, 3), Display-RGB, darf über 1 liegen, wo Licht brennt
```

- Ein Frame ist eine reine Funktion von `f`: kein Zustand zwischen Frames, damit alle Frames parallel rendern.
- Budget: unter 2,5 s CPU pro Frame, Ziel unter 1 s. Bei 1 s pro Frame rendert eine 6-Minuten-Folge (8.640 Frames) auf 8 Kernen in etwa 18 Minuten.
- Szenen in Metern (+X rechts, +Y vorn, +Z oben), damit Größen stimmen: Die Gestalt ist 2,8 m groß, egal wie weit weg.
- Unbewegtes (Himmel, Land, Bäume) wird einmal gemalt und gecacht; pro Frame entsteht nur, was sich bewegt.
- Umgebung: Python 3.12, numpy, opencv, scipy, pycairo, numba, ffmpeg, Versionen fixiert.
- Ausgabe: jeder Shot nahezu verlustfrei nach `out/`, der Master als H.264 in 1080p24 für YouTube.

## Prüfschleife

Kein Shot gilt als fertig, bevor er diese Schleife mindestens viermal durchlaufen hat.

1. Kompiliert der Code? `python -m py_compile`.
2. Standbilder ansehen: ganzer Frame plus 1:1-Ausschnitte von drei Stellen, auf mindestens sechs Frames über den Shot verteilt.
3. Ehrlich die drei Stellen aufschreiben, die am wenigsten wie ein gemaltes Filmbild aussehen, und beheben.
4. Squint-Test in jeder Runde: Gibt es 3–5 klare Wertmassen?
5. Bewegung als Streifen aufeinanderfolgender Frames prüfen, nicht nur als Einzelbilder.
6. Lesbarkeit: verkleinert auf Handygröße und bei halber Helligkeit muss die Hauptform erkennbar bleiben. Dunkle Bilder gehen auf YouTube sonst verloren.
7. Horror-Check: Ist das Unheimliche zu deutlich gezeigt? Dann zurücknehmen.
8. Stoppen, wenn ein Standbild auf Armeslänge als Filmbild durchgeht, oder nach etwa acht Runden.

**Kritiker mit Referenzbildern**

Nach den eigenen Runden prüft ein separater Kritiker-Agent, der den Shot nicht gebaut hat. Er sieht das Bild mit fremden Augen.

- **Referenzen:** 6–10 gemeinfreie Vorbilder in `refs/`, etwa Nachtlandschaften, Nebelbilder, Radierungen oder japanische Geisterbilder des 19. Jahrhunderts. Keine Filmstills und keine geschützten Werke.
- **Vergleich:** Standbilder jeder Einstellung neben den Referenzen. Der Kritiker listet, nach Schwere sortiert, was künstlich, hässlich oder zu deutlich aussieht.
- **Runden:** Die bauende Lane behebt die Punkte, dann folgt die nächste Runde. Schluss nach höchstens fünf Kritiker-Runden oder wenn die letzte Runde nichts Wesentliches mehr findet.

Prüfbilder sind JPEGs in `qa/`; alte werden gelöscht.

## Arbeitsweise mit Claude Code

Diese Bibel liegt als `docs/BIBEL.md` im Repo, und die `CLAUDE.md` verweist darauf; jede Sitzung liest sie zuerst.

**Reihenfolge**

1. Engine-Grundlagen und ein Teststandbild, bis es die Prüfschleife besteht.
2. Das Gestalt-Modul mit einem Posenblatt.
3. Ein Testshot von 5–8 s: Kriechfahrt auf die Gestalt zu, die Laterne flackert, das Licht geht kurz aus, danach steht die Gestalt einen Schritt näher.
4. Ton-Grundlagen: Wind, Drone, Laterne.
5. Die Pilotfolge.

**Lanes bei paralleler Arbeit**

- Engine (Lead), Landschaft und Himmel, Gestalt, Licht und Finish, Ton.
- Jede Lane besitzt ihre Dateien. Fremde Dateien werden nicht geändert; ein Fehler darin wird umgangen und gemeldet.
- Jede Lane meldet kurz zurück, unter 300 Wörtern: geschriebene Dateien, Kosten pro Frame, was stark ist, die ehrlichen Schwachstellen.
- Alles liegt in git, jede fertige Folge bekommt ein Tag. Seeds werden nie ohne Grund geändert.

## Offene Entscheidungen

- [ ] Serientitel und Name des Dorfes (Arbeitsname Unterried)
- [ ] Anthologie mit eigenständigen Folgen oder fortlaufende Geschichte
- [ ] Folgenlänge: 6–10 Minuten oder zum Start kürzer
- [ ] Erzählstimme ja oder nein, und wessen Stimme
- [x] Endgültige Form der Gestalt (12.12.2026, siehe „Die Gestalt“)
- [ ] Name und Herkunft der Gestalt
- [ ] Akzentfarbe des Grauens: krankes Grün oder tiefes Rot
- [ ] Render-Rechner: Kerne, Betriebssystem, pycairo-Installation
- [ ] Kanal: NACHBILD oder ein neuer Kanal
