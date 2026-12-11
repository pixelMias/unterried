# Unterried

Folk-Horror-Serie, gemalt und vertont in reinem Python: keine Bildmodelle, keine Bilddateien, keine Samples.

- Serien-Bibel: [docs/BIBEL.md](docs/BIBEL.md)
- Einstieg für Claude Code: [CLAUDE.md](CLAUDE.md)
- Fremder Code und Lizenzen: [THIRD_PARTY.md](THIRD_PARTY.md)

Werkzeuge (Details in CLAUDE.md):

```bash
python tools/still.py e00_s00            # Prüfbilder nach qa/
python tools/render.py e00_s00 --preview # Vorschau nach out/
```

Erster Test:

```bash
python prototypes/testshot.py render     # schreibt testshot.mp4, 7 s mit Ton
```
