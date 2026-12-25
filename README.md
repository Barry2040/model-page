# modellseite

A [Claude Code](https://claude.com/claude-code) skill that prepares a 3D model for upload to MakerWorld and Printables.

[Deutsch](#deutsch)

You send pictures of your model, or call the skill after building it in SolidCraft. You get an `Upload` folder with:

- a German and an English description, checked for length and equal structure
- `Texte_zum_Kopieren.html`, a page with copy buttons for title, summary, tags and formatted description, and counters for the length limits
- if you want one, a sliced Bambu Studio 3MF with one plate per material. You choose from the printers selected in your Bambu Studio.

The skill does not upload anything. The copy page switches completely between German and English.

## Requirements

- Claude Code
- Python 3.9 or newer, no extra packages
- Bambu Studio, only for the 3MF

Tested on Windows 11 with Python 3.13, Bambu Studio 2.9.1 and the profiles for the Bambu Lab A2L and A1. No test print was made. Printers with two nozzles are not supported. On other systems, set `BAMBU_STUDIO` to the program file and `BAMBU_PROFILES` to the folder that contains `machine`, `process` and `filament`. This is untested.

## Install

```
git clone https://github.com/Barry2040/modellseite.git ~/.claude/skills/modellseite
```

Then type `/modellseite` in Claude Code.

To set your own defaults, create `LOCAL.md` in the skill folder. Git ignores it. Example:

```
- Printer for the 3MF: Bambu Lab A1 0.4 nozzle.
```

## MakerWorld exclusive programs

An exclusive model must not be available on any other site while it takes part, and models made with AI are excluded. See [EXCLUSIVE.md](EXCLUSIVE.md) before you upload to several sites.

## Use the scripts without Claude

```
python build.py <Upload folder>
python make_3mf.py job.json <preview folder>
```

`python make_3mf.py --printers` lists the printers selected in Bambu Studio. `python make_3mf.py --profiles "<printer>"` lists the process and filament profiles for one of them.

`build.py` reads `Beschreibung_DE.md` and `Description_EN.md`. The format is in [SKILL.md](SKILL.md).

`make_3mf.py` reads a job file such as [example/job.json](example/job.json). The STL files must be in print orientation. The example names STL files that are not included.

| Field | Meaning |
|---|---|
| `printer`, `process`, `filament` | Bambu Studio system profile names |
| `bed` | Bed type, for example `Textured PEI Plate` |
| `settings` | Bambu Studio settings, for all parts or for one part |
| `count` | Number of copies, default 1 |

Check the 3MF in Bambu Studio before you publish it.

## Tests

```
python -m unittest
```

## Deutsch

Ein Skill für Claude Code, der ein 3D-Modell für den Upload bei MakerWorld und Printables vorbereitet.

Du schickst Bilder deines Modells oder rufst den Skill nach dem Bauen in SolidCraft auf. Du bekommst einen Ordner `Upload` mit:

- Beschreibung auf Deutsch und Englisch, geprüft auf Länge und gleichen Aufbau
- `Texte_zum_Kopieren.html` mit Kopierknöpfen für Titel, Kurzbeschreibung, Tags und formatierte Beschreibung, dazu Zähler für die Längengrenzen
- auf Wunsch einem fertig geslicten 3MF, eine Platte pro Material. Du wählst aus den Druckern, die in deinem Bambu Studio hinterlegt sind.

Der Skill lädt nichts hoch. Installation: Befehl oben ausführen, dann in Claude Code `/modellseite` eingeben. Eigene Vorgaben wie den Drucker schreibst du in `LOCAL.md` im Skill-Ordner. Die Datei bleibt auf deinem Rechner.

**MakerWorld Exklusiv:** Solange ein Modell teilnimmt, darf es auf keiner anderen Seite stehen, auch nicht auf Printables. Mit KI erzeugte Modelle sind ausgeschlossen. Details stehen in [EXKLUSIV.md](EXKLUSIV.md), eine Kurzfassung in der Kopierseite.

Schau dir das 3MF vor dem Veröffentlichen in Bambu Studio an.

## License

[MIT](LICENSE). Not affiliated with Bambu Lab, MakerWorld, Printables or SolidCraft.
