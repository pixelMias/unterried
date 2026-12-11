# e01 – Die letzte Garbe (The Last Sheaf)

Pilotfolge, Shotliste nach der Shot-Schnittstelle in `docs/BIBEL.md`. Stand: 11.12.2026, Entwurf 1.

**Länge:** 06:46:12 (9756 Frames, 45 Shots) · 1920×1080, 24 fps · Englisch, deutsche Untertitel über YouTube · Anthologie-Folge, für sich abgeschlossen

## Die Folge in drei Sätzen

In Unterried lässt man in jedem Feld die letzte Ecke stehen, für ihn. Ein Bauer mäht seine Ecke trotzdem, und in der Nacht steht eine Vogelscheuche zu viel im Feld. Er trägt eine Garbe als Gabe hinaus, sein Licht geht aus, und am Morgen steht in der Ecke wieder Korn, in einer Farbe, die es nicht geben dürfte.

## Entscheidungen

- **Anthologie:** Die Folge ist abgeschlossen. Wiederkehrend sind nur das Dorf, die Gestalt und die Vogelscheuchen.
- **Menschen:** genau einer, der Bauer, in drei Shots, nie mit Gesicht: winzig beim Mähen (s06), sitzend von hinten (s17), winzig im Lichtkreis (s29). Sonst erzählen Spuren: leere Bank, pendelnder Haken, offene Tür, liegende Laterne.
- **Text:** keine Stimme, nur zwei Texttafeln am Anfang und der Titel am Ende, alles gezeichnet (Bibel: keine Schriften außer selbst gezeichneten).
- **Farbe des Grauens:** krankes Grün `#8a9a5b`, ein einziges Mal: das nachgewachsene Korn (s42/s43).
- **Das Licht nimmt ab** (Regel 3): tiefe Sonne → Dämmerung → Laterne und Mond → nur die getragene Laterne → Schwarz → graues Morgenlicht ohne warme Quelle.

## Texttafeln

| Shot | Text (Englisch) | Deutsch (Untertitel) |
| --- | --- | --- |
| s02 | In Unterried, the last corner of every field is left standing. | In Unterried lässt man in jedem Feld die letzte Ecke stehen. |
| s04 | It is left for him. | Sie bleibt für ihn. |
| s44 | THE LAST SHEAF | Die letzte Garbe |

„Unterried“ ist noch Arbeitsname; ändert sich der Dorfname, ändert sich nur s02.

## Akte

| Akt | Titel | Shots | Von | Bis | Dauer | Inhalt |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Kaltstart | s01–s05 | 00:00:00 | 00:20:12 | 00:20:12 | Zwei Texttafeln setzen die Regel der Welt. Kein Bild, nur Wind und eine ferne Sense. |
| I | Die Ernte | s06–s15 | 00:20:12 | 01:47:12 | 01:27:00 | Später Nachmittag bis Dämmerung. Das Tal zeigt die Regel (überall steht eine Ecke), der Bauer mäht seine trotzdem. Drei Vogelscheuchen, die Laterne wird angezündet. |
| II | Die Nacht | s16–s27 | 01:47:12 | 03:54:12 | 02:07:00 | Mondnacht. Der Ton kündigt an (Rascheln gegen den Wind, Glocke ohne Läuter), dann stehen vier Gestalten im Feld. Die vierte verschwindet, eine der drei steht plötzlich woanders. |
| III | Die Gabe | s28–s38 | 03:54:12 | 05:39:12 | 01:45:00 | Der Bauer trägt eine Garbe zur Ecke, zu sehen ist nur seine Laterne. Das Öl geht aus. Am Rand des Lichts: Finger. Licht aus, zwei Augenpunkte. |
| IV | Der Morgen | s39–s45 | 05:39:12 | 06:46:12 | 01:07:00 | Grauer Nebel. Bank leer, Tür offen, Laterne kalt. In der Ecke steht wieder Korn, in der einzigen falschen Farbe. Im Feld stehen jetzt vier Vogelscheuchen, die vierte trägt einen Hut. |

## Lageplan (Meter, +X rechts, +Y vorn, +Z oben)

Ursprung ist die Haustür des Hofs; das Feld liegt in +Y vor dem Haus. Alle Shots teilen diese Geografie, damit Größen und Blickrichtungen über Schnitte hinweg stimmen.

| Ort / Objekt | Position | Anmerkung |
| --- | --- | --- |
| Hof, Haustür | (0, 0, 0) | Tür und Fenster schauen nach +Y aufs Feld |
| Bank | (2.4, 2.2, 0) | frei im Hof, Blick aufs Feld |
| Laternenpfahl | (2.6, 5.5, 0) | Haken in 1,9 m Höhe |
| Feld | X −40…40, Y 15…95 | steigt nach hinten leicht an |
| Die Ecke mit Pflock | Pflock (33, 88, 0), Ecke X 30…40, Y 85…95 | Pflock 1,2 m mit Strohknoten |
| V1 | (−18, 38, 0), 2,0 m | Hut mit breiter Krempe, Lumpen |
| V2 | (4, 58, 0), 2,2 m | Sackgesicht, ein langer Ärmel |
| V3 | (20, 74, 0), 2,4 m; ab s27 (12, 44, 0) | schmal, die größte; leicht verwechselbar mit der Gestalt |
| Die Gestalt | je nach Shot, siehe Spalte Gestalt | 2,8 m, leicht vorgebeugt |
| Heustadel | (−48, 30, 0) | linker Feldrand |
| Bach | entlang X = −55, Y 0…120 | links hinter dem Heustadel |
| Waldrand | Y 105…115 | Nebel liegt davor in Bändern |
| Kapelle | (−220, 420, 45) | auf dem Hügel, vom Hof aus links hinten |
| Nachbarfelder | X −80…−300, Y 50…400 | nur im Talblick s06, jedes mit stehender Ecke |

## Kamera-Setups

Startwerte für `engine.cam.Camera3D(eye, target, focal)`, im Still feinjustieren. Shots mit gleichem Setup teilen sich die unbewegten Platten in `setup()`; nur Licht und Stimmung wechseln.

| Setup | Name | Kamera | Shots | Bild |
| --- | --- | --- | --- | --- |
| K1 | Hof-Totale (Blick des Bauern) | `eye=(2.0, 3.0, 1.6), target=(6, 70, 2.5), focal=1250` | s12, s13, s16, s21, s24, s29, s38, s39, s43 | Laternenpfahl rechts im Vordergrund, Feld bis zum Waldrand, Ecke rechts hinten. Wichtigste Platte der Folge. |
| K2 | Tele auf die Ecke | `eye=(2.0, 3.0, 1.6), target=(33, 88, 1.3), focal=3800 → 4300` | s22 | Ca. 90 m Abstand; Pflock (1,2 m) als Größenmaß neben der Gestalt. |
| K3 | Ecke, Halbtotale | `eye=(24, 76, 1.4), target=(33, 88, 0.8), focal=1500` | s08, s10, s11, s42 | Ecke mit Pflock in der Bildmitte, Waldrand dahinter. |
| K4 | Talblick | `eye=(-5, -70, 32), target=(-150, 250, 0), focal=1400` | s06 | Vom Hang hinter dem Hof: Nachbarfelder, Kapelle auf dem Hügel, unser Feld unten rechts. |
| K5 | Bank, Rückenansicht | `eye=(2.9, 0.4, 1.35), target=(1.0, 40, 1.5), focal=1400` | s17, s28, s40 | Bank bei (2.4, 2.2), Laternenpfahl (2.6, 5.5) rechts davon, Feld dahinter. |
| K6 | Stoppeln tief | `eye=(6, 30, 0.5), target=(10, 50, 0.6), focal=1600` | s07, s19, s30 | Kamera in Kniehöhe zwischen Stoppeln und Hocken. |
| K7 | Bach | `eye=(-52, 60, 1.0), target=(-56, 66, -0.3), focal=1500` | s18 | Blick schräg aufs Wasser; das Ufer oben liegt außerhalb des Bildes. |
| K8 | Kapelle fern | `eye=(2.0, 3.0, 1.7), target=(-220, 420, 45), focal=5000` | s20 | Kapelle als Silhouette auf dem Hügel. |
| K9 | Vogelscheuche, Tele vom Hof | `eye=(2.0, 3.0, 1.6), target=V-Position + (0, 0, 1.2), focal=3000` | s14, s25, s26, s27, s31 | Je eine Vogelscheuche halbnah; Hintergrund Feld und Nebel. |
| K10 | Laterne, Insert | `eye=(2.6, 4.9, 1.85), target=(2.6, 5.5, 1.9), focal=1800` | s15, s23 | Laterne füllt das mittlere Drittel; Feld unscharf dahinter. |
| K11 | Gegenschuss Ecke → Hof | `eye=(31, 86, 1.5), target=(2, 4, 2), focal=1600` | s33 | Hoffenster klein und warm in der Ferne. |
| K12 | Ecke, Lichtpfütze nah | `eye=(31.5, 86, 0.6), target=(33, 88.2, 0.4), focal=1300` | s32, s34, s35, s36, s41 | Laterne am Boden, Pflock, Garbe; Lichtradius ca. 3 m. |

K1 trägt die Folge: 9 Shots mit einer Geometrie, in drei Lichtstimmungen (Dämmerung, Nacht, Morgen). Die Veränderungen im Feld (Hocken, drei, vier, drei, vier) sind Varianten derselben Platte. Das spart Renderzeit und ist zugleich das Erzählmittel: Der Zuschauer vergleicht immer dasselbe Bild.

## Feldzustände auf K1

Wer wann wo im Feld steht. Gilt für alle Shots mit Blick aufs Feld, damit sich Zählen und Positionen über Schnitte nicht widersprechen. G = die Gestalt, V3′ = V3 an neuer Position (12, 44).

| Shots | Im Feld | Zähler |
| --- | --- | --- |
| s12 | nur Hocken | 0 |
| s13, s16 | V1, V2, V3 | 3 |
| s21, s22 | V1, V2, V3, G in der Ecke (34, 89) | 4 |
| s24–s26 | V1, V2, V3 | 3 |
| s27–s31 | V1, V2, V3′; V3s alter Platz leer (Loch im Boden) | 3 |
| s33 | V1, V2, V3′, G vor dem Hof (6, 18) | 4 |
| s38, s39 | V1, V2, V3′ | 3 |
| s42, s43 | V1, V2, V3′, vierte Figur mit Hut (31, 84) beim grünen Korn | 4 |

## Übersicht

| Shot | Von | Dauer | n | Setup | Titel | Farbskript | Gestalt | Mensch |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| e01_s01 | 00:00:00 | 3.0 s | 72 | — | Schwarz | – |  |  |
| e01_s02 | 00:03:00 | 8.0 s | 192 | — | Tafel 1 | Tafel |  |  |
| e01_s03 | 00:11:00 | 1.5 s | 36 | — | Schwarz | – |  |  |
| e01_s04 | 00:12:12 | 6.0 s | 144 | — | Tafel 2 | Tafel |  |  |
| e01_s05 | 00:18:12 | 2.0 s | 48 | — | Schwarz | – |  |  |
| e01_s06 | 00:20:12 | 14.0 s | 336 | K4 | Talblick | Dämmerung (tiefe Sonne) |  | ● |
| e01_s07 | 00:34:12 | 6.0 s | 144 | K6 | Sense nah | Dämmerung |  |  |
| e01_s08 | 00:40:12 | 10.0 s | 240 | K3 | Die Ecke, davor | Dämmerung |  |  |
| e01_s09 | 00:50:12 | 1.0 s | 24 | — | Schwarz | – |  |  |
| e01_s10 | 00:51:12 | 9.0 s | 216 | K3 | Die Ecke, danach | Dämmerung (Sonne weg) |  |  |
| e01_s11 | 01:00:12 | 6.0 s | 144 | K3 | Pflock nah | Dämmerung |  |  |
| e01_s12 | 01:06:12 | 12.0 s | 288 | K1 | Feld mit Hocken | Dämmerung |  |  |
| e01_s13 | 01:18:12 | 14.0 s | 336 | K1 | Drei Vogelscheuchen | Dämmerung, später |  |  |
| e01_s14 | 01:32:12 | 7.0 s | 168 | K9 | V2 nah | Dämmerung |  |  |
| e01_s15 | 01:39:12 | 8.0 s | 192 | K10 | Die Laterne geht an | Dämmerung → Nacht |  |  |
| e01_s16 | 01:47:12 | 15.0 s | 360 | K1 | Hof-Totale, Nacht | Nacht |  |  |
| e01_s17 | 02:02:12 | 10.0 s | 240 | K5 | Bauer, Rückenansicht | Nacht |  | ● |
| e01_s18 | 02:12:12 | 12.0 s | 288 | K7 | Bach | Nacht | stehen |  |
| e01_s19 | 02:24:12 | 12.0 s | 288 | K6 | Stoppeln, Rascheln | Nacht |  |  |
| e01_s20 | 02:36:12 | 8.0 s | 192 | K8 | Kapelle | Nacht |  |  |
| e01_s21 | 02:44:12 | 14.0 s | 336 | K1 | Vier | Nacht | stehen |  |
| e01_s22 | 02:58:12 | 15.0 s | 360 | K2 | Die Ecke, Tele | Nacht | halb verdeckt |  |
| e01_s23 | 03:13:12 | 5.0 s | 120 | K10 | Laterne, kleiner | Nacht |  |  |
| e01_s24 | 03:18:12 | 12.0 s | 288 | K1 | Drei | Nacht |  |  |
| e01_s25 | 03:30:12 | 6.0 s | 144 | K9 | V1 | Nacht |  |  |
| e01_s26 | 03:36:12 | 6.0 s | 144 | K9 | V2 | Nacht |  |  |
| e01_s27 | 03:42:12 | 12.0 s | 288 | K9 | V3, falsch | Nacht | neigen (ab f132) |  |
| e01_s28 | 03:54:12 | 7.0 s | 168 | K5 | Bank leer | Nacht |  |  |
| e01_s29 | 04:01:12 | 15.0 s | 360 | K1 | Licht im Feld | Nacht |  | ● |
| e01_s30 | 04:16:12 | 10.0 s | 240 | K6 | Licht zieht vorbei | Nacht |  |  |
| e01_s31 | 04:26:12 | 8.0 s | 192 | K9 | Wo V3 stand | Nacht |  |  |
| e01_s32 | 04:34:12 | 12.0 s | 288 | K12 | Die Gabe | Nacht |  |  |
| e01_s33 | 04:46:12 | 14.0 s | 336 | K11 | Der Weg zurück | Nacht | stehen |  |
| e01_s34 | 05:00:12 | 6.0 s | 144 | K12 | Das Öl | Nacht |  |  |
| e01_s35 | 05:06:12 | 9.0 s | 216 | K12 | Am Rand des Lichts | Nacht | greifen (statisch) |  |
| e01_s36 | 05:15:12 | 6.0 s | 144 | K12 | Licht aus | Nacht → Schwarz | Nur Augenpunkte |  |
| e01_s37 | 05:21:12 | 4.0 s | 96 | — | Schwarz | – |  |  |
| e01_s38 | 05:25:12 | 14.0 s | 336 | K1 | Kein Licht mehr | Nacht |  |  |
| e01_s39 | 05:39:12 | 14.0 s | 336 | K1 | Morgen | Dämmerung (Morgen) |  |  |
| e01_s40 | 05:53:12 | 8.0 s | 192 | K5 | Tür offen | Dämmerung (Morgen) |  |  |
| e01_s41 | 06:01:12 | 8.0 s | 192 | K12 | Die Laterne | Dämmerung (Morgen) |  |  |
| e01_s42 | 06:09:12 | 10.0 s | 240 | K3 | Das Korn | Das Grauen |  |  |
| e01_s43 | 06:19:12 | 16.0 s | 384 | K1 | Schlussbild: Vier | Dämmerung (Morgen) + Grauen | stehen |  |
| e01_s44 | 06:35:12 | 8.0 s | 192 | — | Titel | Tafel |  |  |
| e01_s45 | 06:43:12 | 3.0 s | 72 | — | Schwarz | – |  |  |

## Shots im Detail

Jeder Shot wird eine Datei `folgen/e01/sNN.py` mit `class Shot` nach der Bibel. `f` ist lokal (0 … n−1); Ton-Zeitmarken sind ebenfalls lokale Frames.

### Akt 0 – Kaltstart

#### e01_s01 · Schwarz · 3.0 s

```python
id = 'e01_s01'; n = 72
finish = dict(grain=.03, hal=0, vig=0)
```
- **Zeit:** 00:00:00 – 00:03:00 · Farbskript: –
- **Bild:** Schwarzbild, nur Korn.
- **Ton:** f0 Wind blendet aus der Stille ein, weit und kalt · f40 ein einzelner Sensenhieb, sehr fern

#### e01_s02 · Tafel 1 · 8.0 s

```python
id = 'e01_s02'; n = 192
finish = dict(grain=.03, hal=0, vig=.40)
```
- **Zeit:** 00:03:00 – 00:11:00 · Farbskript: Tafel
- **Bild:** Gezeichnete Schrift auf dunklem Papier (`#17141a`), Buchstaben in Mondlicht-Grau (`#c9cfdc`, gedämpft).
- **Text:** „In Unterried, the last corner of every field is left standing.“
- **Pro Frame bewegt:** Papierstruktur und Korn; Linienzittern der Schrift auf Dreiern (Boil)
- **Ton:** Wind · f60 und f140 Sense fern, rhythmisch

#### e01_s03 · Schwarz · 1.5 s

```python
id = 'e01_s03'; n = 36
finish = dict(grain=.03, hal=0, vig=0)
```
- **Zeit:** 00:11:00 – 00:12:12 · Farbskript: –
- **Bild:** Schwarzbild.
- **Ton:** Wind

#### e01_s04 · Tafel 2 · 6.0 s

```python
id = 'e01_s04'; n = 144
finish = dict(grain=.03, hal=0, vig=.40)
```
- **Zeit:** 00:12:12 – 00:18:12 · Farbskript: Tafel
- **Bild:** Wie Tafel 1, eine Zeile, tiefer gesetzt.
- **Text:** „It is left for him.“
- **Pro Frame bewegt:** wie s02
- **Ton:** Wind fällt bei f96 weg · Stille bis zum Schnitt

#### e01_s05 · Schwarz · 2.0 s

```python
id = 'e01_s05'; n = 48
finish = dict(grain=.03, hal=0, vig=0)
```
- **Zeit:** 00:18:12 – 00:20:12 · Farbskript: –
- **Bild:** Schwarzbild.
- **Ton:** f24 Sensenhieb nah und trocken, der einzige laute Ton des Kaltstarts

### Akt I – Die Ernte

#### e01_s06 · Talblick · 14.0 s

```python
id = 'e01_s06'; n = 336
finish = dict(grain=.025, hal=.18, vig=.30)
```
- **Zeit:** 00:20:12 – 00:34:12 · Farbskript: Dämmerung (tiefe Sonne)
- **Kamera:** K4 Talblick · Kriechfahrt 0,4 m vorwärts über die ganze Dauer
- **Bild:** Später Nachmittag. Das Tal: Nachbarfelder schon gemäht, in jedem steht eine kleine Ecke ungeschnittenes Korn (5–6 goldene Flecken, alle verschieden). Kapelle auf dem Hügel. Unten rechts unser Feld, noch halb stehend, darin ein winziger Mäher.
- **Mensch:** Bauer klein (~30 px) beim Mähen, Hut als Silhouette lesbar
- **Licht:** tiefe Sonne `#e8b98a` von links, lange Schatten `#3a3550`
- **Pro Frame bewegt:** Mäher-Loop (4 Zeichnungen auf Dreiern), Korn wogt leicht, Dunst in Bändern
- **Ton:** Wind · Sense rhythmisch fern, alle ~1,6 s · f150 Zither, Motiv „Garbe“ (drei Töne, leicht verstimmt)

#### e01_s07 · Sense nah · 6.0 s

```python
id = 'e01_s07'; n = 144
finish = dict(grain=.025, hal=.18, vig=.30)
```
- **Zeit:** 00:34:12 – 00:40:12 · Farbskript: Dämmerung
- **Kamera:** K6 Stoppeln tief · statisch
- **Bild:** Halme im Gegenlicht, Bildvordergrund. Das Sensenblatt (Cel) zieht zweimal durchs Bild, Halme fallen.
- **Licht:** Gegenlicht, Halme mit Randlicht
- **Pro Frame bewegt:** Sensenblatt auf Zweiern, fallende Halme als Cels auf Zweiern, stehende Halme wiegen
- **Ton:** f30 und f100 Hieb + Halmknistern, synchron

#### e01_s08 · Die Ecke, davor · 10.0 s

```python
id = 'e01_s08'; n = 240
finish = dict(grain=.025, hal=.18, vig=.30)
```
- **Zeit:** 00:40:12 – 00:50:12 · Farbskript: Dämmerung
- **Kamera:** K3 Ecke, Halbtotale · statisch
- **Bild:** Die Ecke: dichtes, stehendes Korn um den Pflock mit Strohknoten. Ruhig, goldene Spitzen.
- **Licht:** Sonne knapp über dem Grat, Ecke noch im Licht
- **Pro Frame bewegt:** Korn wogt, Strohknoten bewegt sich leicht
- **Ton:** Hiebe nähern sich von rechts außerhalb des Bildes, jeder lauter, im Stereo nach links wandernd · Wind fällt ab f200 · f228 letzter Hieb, Schnitt

#### e01_s09 · Schwarz · 1.0 s

```python
id = 'e01_s09'; n = 24
finish = dict(grain=.03, hal=0, vig=0)
```
- **Zeit:** 00:50:12 – 00:51:12 · Farbskript: –
- **Bild:** Schwarzbild.
- **Ton:** f0 ein Hieb, Nachklang

#### e01_s10 · Die Ecke, danach · 9.0 s

```python
id = 'e01_s10'; n = 216
finish = dict(grain=.025, hal=.18, vig=.30)
```
- **Zeit:** 00:51:12 – 01:00:12 · Farbskript: Dämmerung (Sonne weg)
- **Kamera:** K3 Ecke, Halbtotale · statisch
- **Bild:** Gleicher Ausschnitt wie s08: nur Stoppeln. Der Pflock steht allein, abgeschnittene Halme liegen herum.
- **Licht:** Sonne hinter dem Grat, kühler und flacher als in s08
- **Pro Frame bewegt:** lose Halme zittern; sonst nichts
- **Ton:** kein Wind bis f120, dann schwach zurück
- **Prüfpunkt:** Muss exakt die Kamera von s08 haben; nur die Platte ändert sich.

#### e01_s11 · Pflock nah · 6.0 s

```python
id = 'e01_s11'; n = 144
finish = dict(grain=.025, hal=.18, vig=.30)
```
- **Zeit:** 01:00:12 – 01:06:12 · Farbskript: Dämmerung
- **Kamera:** K3 Ecke, Halbtotale · K3 mit focal=4000 auf den Pflock
- **Bild:** Der Pflock nah, der Strohknoten hat sich gelöst, ein Ende hängt.
- **Pro Frame bewegt:** Strohende zittert im Wind
- **Ton:** f60 Kapellenglocke fern, ein Schlag (Abendläuten) · f90 Zither-Motiv, einen Halbton zu tief

#### e01_s12 · Feld mit Hocken · 12.0 s

```python
id = 'e01_s12'; n = 288
finish = dict(grain=.025, hal=.18, vig=.30)
```
- **Zeit:** 01:06:12 – 01:18:12 · Farbskript: Dämmerung
- **Kamera:** K1 Hof-Totale (Blick des Bauern) · Kriechfahrt 0,2 m
- **Bild:** Das Feld gemäht, Garben in Hocken in Reihen, lange violette Schatten. Laterne am Pfahl vorn, noch dunkel. Noch keine Vogelscheuchen.
- **Licht:** Himmel `#2b3550` → `#6b6f86` → `#a08f8a`
- **Pro Frame bewegt:** Stoppeln und Hocken minimal, Dunst am Waldrand
- **Ton:** Wind, Stoppelrascheln breit

#### e01_s13 · Drei Vogelscheuchen · 14.0 s

```python
id = 'e01_s13'; n = 336
finish = dict(grain=.025, hal=.18, vig=.30)
```
- **Zeit:** 01:18:12 – 01:32:12 · Farbskript: Dämmerung, später
- **Kamera:** K1 Hof-Totale (Blick des Bauern) · Kriechfahrt 0,3 m
- **Bild:** Gleicher Ausschnitt, später: Jetzt stehen drei Vogelscheuchen V1–V3 im Feld (die Veränderung passiert im Schnitt). Der Zuschauer soll zählen können.
- **Licht:** tiefer und violetter als s12
- **Pro Frame bewegt:** Lumpen flattern auf Dreiern
- **Ton:** Wind · Lumpenflattern · ab f200 Drone, kaum hörbar
- **Prüfpunkt:** Lesbarkeit: drei Silhouetten müssen verkleinert auf Handygröße zählbar sein.

#### e01_s14 · V2 nah · 7.0 s

```python
id = 'e01_s14'; n = 168
finish = dict(grain=.025, hal=.18, vig=.30)
```
- **Zeit:** 01:32:12 – 01:39:12 · Farbskript: Dämmerung
- **Kamera:** K9 Vogelscheuche, Tele vom Hof · statisch
- **Bild:** V2 halbnah: Sackgesicht ohne Züge, Hut, ein Ärmel aus Lumpen.
- **Licht:** Randlicht vom Himmel
- **Pro Frame bewegt:** Ärmel flattert auf Dreiern
- **Ton:** Lumpenflattern nah, Wind

#### e01_s15 · Die Laterne geht an · 8.0 s

```python
id = 'e01_s15'; n = 192
finish = dict(grain=.035, hal=.35, vig=.40)
```
- **Zeit:** 01:39:12 – 01:47:12 · Farbskript: Dämmerung → Nacht
- **Kamera:** K10 Laterne, Insert · statisch
- **Bild:** Die dunkle Laterne am Pfahl. Ein Streichholzlicht kommt von unterhalb des Bildrands, keine Hand. Die Flamme fängt im Glas und wird ruhig.
- **Licht:** f40 Streichholz-Aufflackern · f48 Flamme fängt · f48–f96 wächst auf volle Größe; Umgebung wird während des Shots zur Nacht
- **Pro Frame bewegt:** Flamme, Lichtflackern auf Glas und Bügel
- **Ton:** f40 Streichholz anreißen · f48 Docht fängt, leises Zischen bleibt

### Akt II – Die Nacht

#### e01_s16 · Hof-Totale, Nacht · 15.0 s

```python
id = 'e01_s16'; n = 360
finish = dict(grain=.035, hal=.35, vig=.40)
```
- **Zeit:** 01:47:12 – 02:02:12 · Farbskript: Nacht
- **Kamera:** K1 Hof-Totale (Blick des Bauern) · statisch
- **Bild:** Mond hinter Wolkenbändern. Feld silbrig dunkel, Hocken, drei Vogelscheuchen als Silhouetten, Nebelbänder am Waldrand. Vorn die brennende Laterne, warmer Hof auf dem Boden.
- **Licht:** Mond `#c9cfdc`, Laterne `#ffb458`, Kern `#fff0c8`; Nebel streut den Laternenschein zu einem Hof
- **Pro Frame bewegt:** Nebel treibt nach links, Flamme, Wolken langsam
- **Ton:** Wind · Laterne zischt · Drone leise
- **Prüfpunkt:** Referenzbild für s21, s24, s38: gleiche Kamera, gleiche Platte.

#### e01_s17 · Bauer, Rückenansicht · 10.0 s

```python
id = 'e01_s17'; n = 240
finish = dict(grain=.035, hal=.35, vig=.40)
```
- **Zeit:** 02:02:12 – 02:12:12 · Farbskript: Nacht
- **Kamera:** K5 Bank, Rückenansicht · statisch
- **Bild:** Der Bauer sitzt auf der Bank, Rücken zur Kamera, Hut. Rechts die Laterne am Pfahl, dahinter das dunkle Feld.
- **Mensch:** Bauer sitzend, von hinten, regungslos
- **Licht:** Laterne als Randlicht auf Schulter und Hutkrempe
- **Pro Frame bewegt:** Statisches Cel; Atmen als 2-px-Schulterbewegung auf Dreiern
- **Ton:** wie s16 · f150 Bank knarrt

#### e01_s18 · Bach · 12.0 s

```python
id = 'e01_s18'; n = 288
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 02:12:12 – 02:24:12 · Farbskript: Nacht
- **Kamera:** K7 Bach · statisch
- **Bild:** Bachoberfläche, das Mondlicht zerbrochen in Wellen. Oben im Spiegelbild, auf dem Kopf: etwas Hohes, Dünnes am anderen Ufer. Das Ufer selbst liegt außerhalb des Bildes.
- **Gestalt:** stehen · pos (-58, 70, 0) · nur als Spiegelung, von den Wellen verzerrt, Form bleibt
- **Licht:** Mond im Wasser
- **Pro Frame bewegt:** Wellen (Remap der Spiegelung); die Gestalt selbst bewegt sich nicht
- **Ton:** Bach plätschert · f150 das Plätschern bricht ab, das Wasser bewegt sich weiter
- **Prüfpunkt:** Horror-Check: Die Spiegelung muss als Ast oder Pfahl durchgehen können.

#### e01_s19 · Stoppeln, Rascheln · 12.0 s

```python
id = 'e01_s19'; n = 288
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 02:24:12 – 02:36:12 · Farbskript: Nacht
- **Kamera:** K6 Stoppeln tief · statisch
- **Bild:** Stoppeln und eine Hocke im Mondlicht. Nichts bewegt sich außer dem Nebel.
- **Licht:** Mond, Schatten `#141826`
- **Pro Frame bewegt:** Nebel treibt nach links
- **Ton:** f60 Rascheln beginnt außerhalb des Bildes rechts und wandert gegen den Wind nach rechts · f250 Rascheln stoppt · 2 s Stille

#### e01_s20 · Kapelle · 8.0 s

```python
id = 'e01_s20'; n = 192
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 02:36:12 – 02:44:12 · Farbskript: Nacht
- **Kamera:** K8 Kapelle fern · statisch
- **Bild:** Die Kapelle als Silhouette vor mondhellen Wolken.
- **Pro Frame bewegt:** Wolken ziehen langsam
- **Ton:** kein Wind · f72 die Glocke schlägt einmal, langer Nachklang; niemand läutet

#### e01_s21 · Vier · 14.0 s

```python
id = 'e01_s21'; n = 336
finish = dict(grain=.035, hal=.35, vig=.40)
```
- **Zeit:** 02:44:12 – 02:58:12 · Farbskript: Nacht
- **Kamera:** K1 Hof-Totale (Blick des Bauern) · statisch
- **Bild:** Wie s16. Jetzt stehen vier Gestalten im Feld. Die vierte steht rechts hinten in der Ecke beim Pflock, größer, leicht vornübergebeugt, Nebel bis zur Hüfte. Kein Musikakzent: Der Zuschauer muss selbst zählen.
- **Gestalt:** stehen · pos (34, 89, 0) · keine Augenpunkte sichtbar
- **Licht:** wie s16, Laternenflamme etwas kleiner
- **Pro Frame bewegt:** wie s16
- **Ton:** Wind leise zurück · Laterne
- **Prüfpunkt:** Vergleich mit s16 nebeneinander: Die vierte Figur muss auffallen, aber nicht sofort.

#### e01_s22 · Die Ecke, Tele · 15.0 s

```python
id = 'e01_s22'; n = 360
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 02:58:12 – 03:13:12 · Farbskript: Nacht
- **Kamera:** K2 Tele auf die Ecke · langsame Brennweitenfahrt 3800 → 4300 (Ersatz für eine Kriechfahrt bei 90 m Abstand)
- **Bild:** Die vierte Gestalt halb im Nebel, Mond als Randlicht auf einer Schulter. Der Pflock daneben zeigt die Größe: 1,2 m gegen 2,8 m.
- **Gestalt:** halb verdeckt · pos (34, 89, 0) · Linienzittern pro Zeichnung auf Vierern
- **Licht:** Mond-Randlicht, Fläche `#0d0c12`
- **Pro Frame bewegt:** Nebel; die Gestalt steht still
- **Ton:** Drone schwillt leicht an · f200 hohes Streicher-Flageolett

#### e01_s23 · Laterne, kleiner · 5.0 s

```python
id = 'e01_s23'; n = 120
finish = dict(grain=.035, hal=.35, vig=.40)
```
- **Zeit:** 03:13:12 – 03:18:12 · Farbskript: Nacht
- **Kamera:** K10 Laterne, Insert · statisch
- **Bild:** Die Flamme ist kleiner als in s15, das Glas rußt an einer Seite.
- **Pro Frame bewegt:** Flamme unruhig
- **Ton:** Zischen unruhig · f70 Knacken im Docht

#### e01_s24 · Drei · 12.0 s

```python
id = 'e01_s24'; n = 288
finish = dict(grain=.035, hal=.35, vig=.40)
```
- **Zeit:** 03:18:12 – 03:30:12 · Farbskript: Nacht
- **Kamera:** K1 Hof-Totale (Blick des Bauern) · statisch
- **Bild:** Wie s16. Die Ecke ist leer, es stehen wieder drei. Scheinbare Entwarnung.
- **Licht:** Laterne kleiner als in s21
- **Pro Frame bewegt:** wie s16
- **Ton:** Wind normal, Drone weg

#### e01_s25 · V1 · 6.0 s

```python
id = 'e01_s25'; n = 144
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 03:30:12 – 03:36:12 · Farbskript: Nacht
- **Kamera:** K9 Vogelscheuche, Tele vom Hof · statisch
- **Bild:** V1 halbnah im Mondlicht. Normal.
- **Pro Frame bewegt:** Lumpen auf Dreiern
- **Ton:** Wind

#### e01_s26 · V2 · 6.0 s

```python
id = 'e01_s26'; n = 144
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 03:36:12 – 03:42:12 · Farbskript: Nacht
- **Kamera:** K9 Vogelscheuche, Tele vom Hof · statisch
- **Bild:** V2 halbnah, wie s14, nur Nacht. Normal.
- **Pro Frame bewegt:** Ärmel auf Dreiern
- **Ton:** Wind

#### e01_s27 · V3, falsch · 12.0 s

```python
id = 'e01_s27'; n = 288
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 03:42:12 – 03:54:12 · Farbskript: Nacht
- **Kamera:** K9 Vogelscheuche, Tele vom Hof · statisch
- **Bild:** V3, aber sie steht nicht mehr bei (20, 74), sondern näher bei (12, 44): größer im Bild, als sie sein dürfte. Eine Wolke schiebt sich vor den Mond (f96–f132). Als das Licht zurückkommt, ist der Kopf zur Seite geneigt.
- **Gestalt:** neigen (ab f132) · pos (12, 44, 0) · gezeichnet als V3 (Props), der Kopf neigt sich nach der Gestalt-Regel. Ob es V3 oder die Gestalt ist, bleibt offen; die Veränderung passiert nur im Dunkel.
- **Licht:** Mond, f96–f132 abgedunkelt auf ca. 30 %
- **Pro Frame bewegt:** Wolkenschatten über das Feld, Lumpen
- **Ton:** Stille f80–f140 (Ton fällt weg vor dem Schrecken) · f140 ein tiefer, verstimmter Hackbrettton
- **Prüfpunkt:** Horror-Check: Die Neigung muss klein bleiben (ca. 12°).

### Akt III – Die Gabe

#### e01_s28 · Bank leer · 7.0 s

```python
id = 'e01_s28'; n = 168
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 03:54:12 – 04:01:12 · Farbskript: Nacht
- **Kamera:** K5 Bank, Rückenansicht · statisch
- **Bild:** Wie s17, aber die Bank ist leer und der Haken am Pfahl auch. Der Haken pendelt noch.
- **Licht:** nur Mond, das Feld dunkler als vorher
- **Pro Frame bewegt:** Haken pendelt aus
- **Ton:** f0–f160 Schritte auf Stoppeln entfernen sich, Stroh raschelt (er trägt eine Garbe)

#### e01_s29 · Licht im Feld · 15.0 s

```python
id = 'e01_s29'; n = 360
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 04:01:12 – 04:16:12 · Farbskript: Nacht
- **Kamera:** K1 Hof-Totale (Blick des Bauern) · statisch
- **Bild:** Hof-Totale ohne Laterne im Vordergrund. Ein kleiner warmer Lichtkreis wandert von links vorn durchs Feld Richtung Ecke. Darin eine winzige dunkle Silhouette mit einer Garbe. Als der Lichtkreis V1 passiert, bekommen ihre Lumpen kurz Randlicht.
- **Mensch:** Bauer winzig (~40 px), fast nur Lichtkreis
- **Licht:** wandernde Laterne, Radius ca. 3 m; ihre Position ist eine Funktion von f (Pfad als Spline)
- **Pro Frame bewegt:** Lichtkreis, Geh-Loop (4 Zeichnungen auf Dreiern)
- **Ton:** Schritte fern · Laternenbügel knarrt

#### e01_s30 · Licht zieht vorbei · 10.0 s

```python
id = 'e01_s30'; n = 240
finish = dict(grain=.035, hal=.35, vig=.40)
```
- **Zeit:** 04:16:12 – 04:26:12 · Farbskript: Nacht
- **Kamera:** K6 Stoppeln tief · statisch
- **Bild:** Kamera tief in den Stoppeln. Der Lichtkreis wandert von links nach rechts durchs Bild, beleuchtet Halme und den Fuß von V2 (Pfahl und Strohfüße). Dahinter wird es wieder dunkel.
- **Licht:** Lichtkreis bewegt sich als Funktion von f über die Platte
- **Pro Frame bewegt:** Licht, Halmschatten wandern
- **Ton:** f60–f180 Schritte nah · Stroh

#### e01_s31 · Wo V3 stand · 8.0 s

```python
id = 'e01_s31'; n = 192
finish = dict(grain=.035, hal=.35, vig=.40)
```
- **Zeit:** 04:26:12 – 04:34:12 · Farbskript: Nacht
- **Kamera:** K9 Vogelscheuche, Tele vom Hof · statisch
- **Bild:** Das Licht erreicht V3s alten Platz bei (20, 74): leer, nur das Loch, in dem ihr Pfahl steckte. Das Licht zieht weiter.
- **Licht:** Lichtkreis kommt von links, bleibt kurz, geht nach rechts
- **Pro Frame bewegt:** Licht
- **Ton:** f100 die Schritte stocken · f150 gehen weiter

#### e01_s32 · Die Gabe · 12.0 s

```python
id = 'e01_s32'; n = 288
finish = dict(grain=.035, hal=.35, vig=.40)
```
- **Zeit:** 04:34:12 – 04:46:12 · Farbskript: Nacht
- **Kamera:** K12 Ecke, Lichtpfütze nah · statisch
- **Bild:** Die Ecke: Die Laterne steht am Boden beim Pflock, die Garbe aufrecht daneben (bereits hingestellt, Schnitt). Um den Lichtkreis herum Blauschwarz.
- **Licht:** Laterne am Boden, Radius ca. 3 m, kurzer Abfall
- **Pro Frame bewegt:** Flamme, Halmschatten
- **Ton:** Wind fällt f0–f96 auf null · ab f96 nur das Zischen der Laterne

#### e01_s33 · Der Weg zurück · 14.0 s

```python
id = 'e01_s33'; n = 336
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 04:46:12 – 05:00:12 · Farbskript: Nacht
- **Kamera:** K11 Gegenschuss Ecke → Hof · statisch
- **Bild:** Gegenschuss von der Ecke zum Hof: das Hoffenster klein und warm in der Ferne, Nebel. Davor Hocken und die Silhouetten der Vogelscheuchen vor dem schwachen Schein. Es sind vier. Die vierte steht zwischen ihm und dem Haus.
- **Gestalt:** stehen · pos (6, 18, 0) · Silhouette gegen das Fensterlicht, kein Randlicht
- **Licht:** Hoffenster `#ffc46b` fern, Nebelhof darum
- **Pro Frame bewegt:** Nebel
- **Ton:** Stille · sehr tiefer Sub-Drone

#### e01_s34 · Das Öl · 6.0 s

```python
id = 'e01_s34'; n = 144
finish = dict(grain=.035, hal=.35, vig=.40)
```
- **Zeit:** 05:00:12 – 05:06:12 · Farbskript: Nacht
- **Kamera:** K12 Ecke, Lichtpfütze nah · K12 mit focal=3000 auf die Laterne
- **Bild:** Insert der Laterne am Boden: Die Flamme schrumpft und flackert, das Öl ist zu Ende.
- **Pro Frame bewegt:** Flamme, Licht pumpt
- **Ton:** Docht knistert, setzt aus, fängt sich

#### e01_s35 · Am Rand des Lichts · 9.0 s

```python
id = 'e01_s35'; n = 216
finish = dict(grain=.04, hal=.30, vig=.45)
```
- **Zeit:** 05:06:12 – 05:15:12 · Farbskript: Nacht
- **Kamera:** K12 Ecke, Lichtpfütze nah · statisch
- **Bild:** Der Rand des Lichtkreises. Ganz außen im schwachen Licht: lange, dünne Finger nahe am Boden, ein Stück Unterarm. Keine Bewegung. Mit jedem Flackern stehen die Finger etwas näher; die Veränderung fällt immer ins Dunkel.
- **Gestalt:** greifen (statisch) · Hand bei ca. (34.5, 90.5, 0.3), springt in jedem Flacker-Dunkel 15 cm näher
- **Licht:** Flackerkurve mit 3 kurzen Aussetzern (f60, f120, f170)
- **Pro Frame bewegt:** nur das Licht
- **Ton:** Stille · f150 ein einzelner tiefer Ton

#### e01_s36 · Licht aus · 6.0 s

```python
id = 'e01_s36'; n = 144
finish = dict(grain=.04, hal=.30, vig=.45)
```
- **Zeit:** 05:15:12 – 05:21:12 · Farbskript: Nacht → Schwarz
- **Kamera:** K12 Ecke, Lichtpfütze nah · statisch
- **Bild:** Die Flamme stirbt, Blende „Licht aus“ (f24–f60). Im Schwarz bei f84 zwei Augenpunkte in 2,6 m Höhe, sie spiegeln die Glut des Dochts. f130 die Glut erlischt, Schwarz.
- **Gestalt:** Nur Augenpunkte · Kopf bei ca. (33.8, 89.6, 2.6)
- **Licht:** Docht-Glut `#ffb458` sehr schwach
- **Pro Frame bewegt:** Glut, Augenreflexe
- **Ton:** Absolute Stille f0–f120 · f130 ein Halm knackt. Kein Schock-Akzent.
- **Prüfpunkt:** Einziger Shot mit Augenpunkten. Bei halber Helligkeit noch sichtbar?

#### e01_s37 · Schwarz · 4.0 s

```python
id = 'e01_s37'; n = 96
finish = dict(grain=.03, hal=0, vig=0)
```
- **Zeit:** 05:21:12 – 05:25:12 · Farbskript: –
- **Bild:** Schwarzbild.
- **Ton:** Wind kommt fern zurück · einmal Strohrascheln

#### e01_s38 · Kein Licht mehr · 14.0 s

```python
id = 'e01_s38'; n = 336
finish = dict(grain=.035, hal=.25, vig=.38)
```
- **Zeit:** 05:25:12 – 05:39:12 · Farbskript: Nacht
- **Kamera:** K1 Hof-Totale (Blick des Bauern) · statisch
- **Bild:** Hof-Totale: Nirgends brennt mehr eine Laterne, der Pfahl vorn ist leer. Bei f96 reißt die Wolke auf, im Mondlicht stehen drei Vogelscheuchen.
- **Licht:** erst fast nur Himmel, ab f96 Mond
- **Pro Frame bewegt:** Wolken, Nebel
- **Ton:** Wind, sonst nichts · Drone endet

### Akt IV – Der Morgen

#### e01_s39 · Morgen · 14.0 s

```python
id = 'e01_s39'; n = 336
finish = dict(grain=.03, hal=.12, vig=.32)
```
- **Zeit:** 05:39:12 – 05:53:12 · Farbskript: Dämmerung (Morgen)
- **Kamera:** K1 Hof-Totale (Blick des Bauern) · statisch
- **Bild:** Grauer Morgennebel. Stoppeln, Hocken, drei Vogelscheuchen blass im Nebel. Ruhig.
- **Licht:** Himmel `#2b3550` → `#6b6f86`, kaum Schatten
- **Pro Frame bewegt:** Nebel, sehr langsam
- **Ton:** Wind · Morgenläuten fern, drei Schläge

#### e01_s40 · Tür offen · 8.0 s

```python
id = 'e01_s40'; n = 192
finish = dict(grain=.03, hal=.12, vig=.32)
```
- **Zeit:** 05:53:12 – 06:01:12 · Farbskript: Dämmerung (Morgen)
- **Kamera:** K5 Bank, Rückenansicht · K5 mit target=(0.0, 0.0, 1.2), Tür im Bild
- **Bild:** Bank leer. Die Haustür steht offen, dahinter das Dunkel des Innenraums (`#17141a`). Laternenpfahl leer.
- **Pro Frame bewegt:** Tür bewegt sich minimal im Wind
- **Ton:** f60 und f140 Türangel knarrt

#### e01_s41 · Die Laterne · 8.0 s

```python
id = 'e01_s41'; n = 192
finish = dict(grain=.03, hal=.12, vig=.32)
```
- **Zeit:** 06:01:12 – 06:09:12 · Farbskript: Dämmerung (Morgen)
- **Kamera:** K12 Ecke, Lichtpfütze nah · statisch
- **Bild:** Die Ecke: Die Laterne liegt auf der Seite, kalt, das Glas verrußt. Die Garbe ist weg. Der Pflock.
- **Pro Frame bewegt:** Tautropfen fällt von der Laterne (f110)
- **Ton:** Wind · Tropfen

#### e01_s42 · Das Korn · 10.0 s

```python
id = 'e01_s42'; n = 240
finish = dict(grain=.03, hal=.12, vig=.32)
```
- **Zeit:** 06:09:12 – 06:19:12 · Farbskript: Das Grauen
- **Kamera:** K3 Ecke, Halbtotale · statisch
- **Bild:** Gleicher Ausschnitt wie s08 und s10: Um den Pflock steht wieder Korn, mannshoch und dicht, in krankem Grün (`#8a9a5b`), der einzigen falschen Farbe. Es wiegt sich, obwohl der Nebel still steht.
- **Licht:** diffuses Morgenlicht
- **Pro Frame bewegt:** das grüne Korn wogt, der Nebel nicht
- **Ton:** Rascheln von stehendem Korn ohne Wind · f120 Zither-Motiv aus s06, diesmal richtig gestimmt
- **Prüfpunkt:** Grün höchstens einmal pro Folge: s42 und s43 sind derselbe Moment.

#### e01_s43 · Schlussbild: Vier · 16.0 s

```python
id = 'e01_s43'; n = 384
finish = dict(grain=.03, hal=.12, vig=.32)
```
- **Zeit:** 06:19:12 – 06:35:12 · Farbskript: Dämmerung (Morgen) + Grauen
- **Kamera:** K1 Hof-Totale (Blick des Bauern) · Kriechfahrt 0,5 m
- **Bild:** Hof-Totale im Morgen: das gemähte Feld, rechts hinten der kleine grüne Fleck der Ecke. Im Feld stehen vier Vogelscheuchen. Die vierte steht beim grünen Korn und trägt einen Hut wie der Bauer.
- **Gestalt:** stehen · pos (31, 84, 0) · als Vogelscheuche lesbar, Hut-Silhouette wie in s06/s17
- **Licht:** wie s39
- **Pro Frame bewegt:** Nebel
- **Ton:** Wind · f300 Ton weg · harter Schnitt auf Schwarz am Ende
- **Prüfpunkt:** Zweideutigkeit: Ist es der Lange, ist es der Bauer? Beides muss möglich bleiben.

#### e01_s44 · Titel · 8.0 s

```python
id = 'e01_s44'; n = 192
finish = dict(grain=.03, hal=0, vig=.40)
```
- **Zeit:** 06:35:12 – 06:43:12 · Farbskript: Tafel
- **Bild:** Gezeichneter Titel auf dunklem Papier, darunter klein der deutsche Titel.
- **Text:** „THE LAST SHEAF · Die letzte Garbe“
- **Pro Frame bewegt:** wie s02
- **Ton:** Zither-Motiv, ein Glockenschlag

#### e01_s45 · Schwarz · 3.0 s

```python
id = 'e01_s45'; n = 72
finish = dict(grain=.03, hal=0, vig=0)
```
- **Zeit:** 06:43:12 – 06:46:12 · Farbskript: –
- **Bild:** Schwarzbild (danach optional Abspann).
- **Ton:** Nachklang der Glocke

## Die Gestalt in dieser Folge

Sie erscheint in Stufen, jedes Mal etwas deutlicher, aber nie ganz.

| Shot | Pose | Wie man sie sieht |
| --- | --- | --- |
| e01_s18 | stehen | pos (-58, 70, 0) · nur als Spiegelung, von den Wellen verzerrt, Form bleibt |
| e01_s21 | stehen | pos (34, 89, 0) · keine Augenpunkte sichtbar |
| e01_s22 | halb verdeckt | pos (34, 89, 0) · Linienzittern pro Zeichnung auf Vierern |
| e01_s27 | neigen (ab f132) | pos (12, 44, 0) · gezeichnet als V3 (Props), der Kopf neigt sich nach der Gestalt-Regel. Ob es V3 oder die Gestalt ist, bleibt offen; die Veränderung passiert nur im Dunkel. |
| e01_s33 | stehen | pos (6, 18, 0) · Silhouette gegen das Fensterlicht, kein Randlicht |
| e01_s35 | greifen (statisch) | Hand bei ca. (34.5, 90.5, 0.3), springt in jedem Flacker-Dunkel 15 cm näher |
| e01_s36 | Nur Augenpunkte | Kopf bei ca. (33.8, 89.6, 2.6) |
| e01_s43 | stehen | pos (31, 84, 0) · als Vogelscheuche lesbar, Hut-Silhouette wie in s06/s17 |

Bewegung im Bild hat sie nie. Jede Veränderung (s21 → s24, s27, s35) fällt in einen Schnitt, eine Wolke oder ein Flackern (Regel 2). In s21, s27 und s43 steht sie zwischen den Vogelscheuchen und soll mit ihnen verwechselbar sein.

## Ton-Leitfaden

- **Wind** ist der Grundton und das Barometer: Er setzt aus vor s05, s10, s20, s32 und s36. Stille heißt Gefahr.
- **Sense:** gefilterter Rauschstoß mit metallischem Resonanzanteil, Hiebe in festem Rhythmus (ca. 1,6 s).
- **Laterne:** leises Zischen, ab s23 unruhig, in s34 Aussetzer. Sie ist die hörbare Uhr der Nacht.
- **Glocke:** dreimal in der Folge, jedes Mal mit anderer Bedeutung: Abendläuten (s11), nachts ohne Läuter (s20), Morgenläuten (s39). Am Ende ein Schlag im Titel.
- **Zither-Motiv „Garbe“:** drei Töne. Leicht verstimmt im Talblick (s06), einen Halbton zu tief nach dem Schnitt der Ecke (s11), richtig gestimmt beim grünen Korn (s42). Es ist die einzige Melodie der Folge.
- **Drone:** ab s13 kaum hörbar, in Akt II präsent, endet mit s38. Akt IV hat keine Musik außer dem Motiv.
- **Mischung:** −14 LUFS integriert, Spitzen unter −1 dBTP (Bibel). Die lautesten Momente sind der Sensenhieb in s05 und die Glocke in s20, nicht der Horror.

## Was dafür gebaut werden muss

Neu gegenüber Engine und Prototypen:

- **`engine/gestalt.py`** mit den Posen stehen, neigen, greifen, halb verdeckt (Bibel-Reihenfolge Schritt 2); zusätzlich ein Modus „nur Augenpunkte“ und einer „nur Spiegelung“.
- **Tafel-Modul:** eigenes, gezeichnetes Strichalphabet (Großbuchstaben, Kleinbuchstaben, Satzzeichen) über `engine.ink`, mit Druck und Zittern. Keine Schriftdatei.
- **Props als Cels:** Vogelscheuchen V1–V3 (alle verschieden), Pflock mit Strohknoten, Hocken (prozedural, keine zwei gleich), Laterne (hängend, am Boden stehend, liegend), Bank, Sensenblatt, Haustür.
- **Bauer als Cel:** drei Zeichnungsgruppen, nämlich Mähen klein (4 Zeichnungen), Sitzen von hinten (1 Zeichnung plus Atem-Variante) und Gehen klein mit Garbe (4 Zeichnungen). Mehr Mensch braucht die Folge nicht.
- **Feld in Zuständen:** stehendes Korn, Stoppeln mit Hocken, grünes Korn in der Ecke. Wenn das als ein Platten-Generator mit Parametern gebaut wird, lassen sich alle K1-Shots daraus ableiten.
- **Wandernde Lichtquelle:** Laternenlicht als Funktion von f über einer gecachten Platte (s29–s31). Das ist der teuerste Lichtfall der Folge.
- **Wasser mit Spiegelung** (s18): Remap der gespiegelten Platte mit Wellenfeld.

## Budget

- 9756 Frames gesamt, davon 876 Schwarzbild oder Tafel (billig).
- Bei 1 s pro Frame: ca. 2.7 CPU-Stunden, auf 8 Kernen ca. 20 Minuten (Rechnung wie in der Bibel).
- 9 Shots auf K1 und 5 auf K12: Je Setup wird die Landschaft einmal gemalt; Stimmungen und Zustände sind Varianten.

## Offen für Entwurf 2

- Texttafeln und Titel gegenlesen; wirkt „for him“ stark genug oder zu deutlich?
- Bleibt der Hut am Ende (s43), oder ist die Andeutung, dass der Bauer zur Vogelscheuche wurde, zu deutlich? Alternative: die vierte ohne Hut, nur größer.
- Die Bachspiegelung (s18) ist ein Abstecher weg vom Bauern. Behalten oder streichen? Ohne sie ist die Folge 12 s kürzer und noch stärker auf das Feld konzentriert.
- Morgenpalette: Die Bibel hat nur „Dämmerung“; für Akt IV ist sie hier entsättigt und ohne warme Töne verwendet. Eventuell als eigene Zeile ins Farbskript aufnehmen.
