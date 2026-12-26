<p align="center">
  <img src="docs/banner.svg" alt="Model Page – Modellseiten für MakerWorld und Printables" width="100%">
</p>

<p align="center">
  <b>Bilder vom 3D-Modell schicken, fertige Modellseite bekommen – auf Deutsch und Englisch.</b><br>
  Ein Skill für <a href="https://claude.com/claude-code">Claude Code</a>: Beschreibung, Tags, Kopierseite und auf Wunsch ein fertig geslictes 3MF.
</p>

<p align="center">
  <a href="#-loslegen"><b>▶ Installieren und mit /model-page starten</b></a><br>
  🇬🇧 <a href="README.en.md">English version</a>
</p>

> [!WARNING]
> **Vibe-coded:** Dieses Projekt ist mit KI-Unterstützung (Claude) im „Vibe Coding“ entstanden – im Gespräch, Schritt für Schritt.
> Bei jedem Push laufen automatische Tests, trotzdem **kann es Fehler enthalten**. Lies die Texte durch und öffne das 3MF einmal in Bambu Studio, bevor du etwas veröffentlichst.
> Fehler und Ideen gerne als [Issue](https://github.com/Barry2040/model-page/issues) melden.

<p align="center">
  <img src="docs/screenshot.png" alt="Die Kopierseite: Titel, Kurzbeschreibung, Tags und Beschreibung mit Kopierknöpfen und Zählern" width="100%">
</p>

---

## ✨ Funktionen

| | |
|---|---|
| 📸 **Aus Bildern oder CAD** | Bilder schicken oder den Skill direkt nach dem Bauen in SolidCraft aufrufen. Fehlende Angaben fragt er nach, statt sie zu erfinden |
| 🌍 **Zwei Sprachen** | Deutsche und englische Beschreibung mit gleichem Aufbau |
| 📋 **Kopierseite** | Eine HTML-Datei mit Kopierknöpfen. Überschriften, Listen und Fettdruck bleiben beim Kopieren erhalten. Läuft offline |
| 🔢 **Zähler** | Zeigt, wie viel Platz bei Titel, Kurzbeschreibung und Tags noch ist. Ist etwas zu lang, gibt es eine Fehlermeldung |
| 🏷️ **Tags für beide Portale** | Printables: alle in einem Feld, mit Leerzeichen getrennt. MakerWorld: ein Knopf pro Tag |
| 🖨️ **Fertiges 3MF** | *Optional.* Eine Platte pro Material, Einstellungen pro Teil, angeordnet und gesliced mit Bambu Studio. Du wählst aus den Druckern, die in deinem Bambu Studio hinterlegt sind |
| 🗂️ **Kategorie** | Schlägt die passende MakerWorld-Kategorie vor, geprüft gegen die [Kategorienliste](CATEGORIES.md) |
| 🚀 **Boost-Text** | Ein zum Modell passender Text für das Feld „Boost Me“ auf MakerWorld |
| 🧾 **Texte für Druckprofile** | Eigener Titel und eigene Beschreibung für jedes Druckprofil auf MakerWorld, ebenfalls mit Kopierknöpfen |
| 🔒 **Exklusiv-Hinweis** | Erklärt, was bei MakerWorld Exklusiv erlaubt ist, wenn du auch auf anderen Seiten hochladen willst |
| 🙈 **Blick auf Privates** | Der Skill achtet auf Zimmer, Gesichter und Adressen in deinen Bildern und weist dich darauf hin |

Der Skill lädt nichts hoch. Das machst du selbst.

## 🚀 Loslegen

| Du brauchst | Wofür |
|---|---|
| [Claude Code](https://claude.com/claude-code) | für den Skill |
| Python ab 3.9 | für die Kopierseite, ohne Zusatzpakete |
| Bambu Studio | nur für das 3MF |

**1. Installieren** (PowerShell, macOS- oder Linux-Terminal):

```bash
git clone https://github.com/Barry2040/model-page.git ~/.claude/skills/model-page
```

**2. Starten:** In Claude Code `/model-page` eingeben und Bilder dazugeben.

**3. Hochladen:** `Upload/Texte_zum_Kopieren.html` öffnen, Felder kopieren, im Portal einfügen.

> [!TIP]
> Eigene Vorgaben, zum Beispiel deinen Drucker, schreibst du in eine Datei `LOCAL.md` im Skill-Ordner. Git ignoriert sie, sie bleibt auf deinem Rechner.
> Beispiel: `- Printer for the 3MF: Bambu Lab A1 0.4 nozzle.`

## 📦 Das bekommst du

| Im Ordner `Upload` | Inhalt |
|---|---|
| `Beschreibung_DE.md`, `Description_EN.md` | die Texte |
| `Texte_zum_Kopieren.html` | die Kopierseite |
| STEP-Dateien | die Teile zum Bearbeiten, wenn das Modell als CAD vorliegt |
| 3MF | *optional*, fertig gesliced |

## 🖨️ 3MF mit Bambu Studio

> [!NOTE]
> Getestet unter Windows 11 mit Bambu Studio 2.9.1 und den Profilen für Bambu Lab A2L und A1. Ein Testdruck wurde nicht gemacht. Drucker mit zwei Düsen gehen nicht. macOS und Linux sind ungetestet.

<details>
<summary>Skripte ohne Claude benutzen <i>(aufklappen)</i></summary>

```bash
python build.py example
python make_3mf.py --printers
python make_3mf.py --profiles "Bambu Lab A1 0.4 nozzle"
python make_3mf.py job.json vorschau
```

| Befehl | Was |
|---|---|
| `build.py <Ordner>` | baut die Kopierseite aus den beiden Textdateien. Fertige Beispieltexte liegen in [`example/`](example) |
| `make_3mf.py --printers` | listet die Drucker, die in Bambu Studio ausgewählt sind |
| `make_3mf.py --profiles "<Drucker>"` | listet passende Druck- und Filamentprofile |
| `make_3mf.py job.json <Ordner>` | baut und sliced das 3MF, Vorschaubilder landen im Ordner |

Die Job-Datei sieht aus wie [`example/job.json`](example/job.json). Die STL-Dateien darin sind nur Beispielnamen. Deine STLs müssen schon in Druckausrichtung liegen.

| Feld | Bedeutung |
|---|---|
| `printer`, `process`, `filament` | Namen der Systemprofile aus Bambu Studio |
| `bed` | Druckplatte, z. B. `Textured PEI Plate` |
| `settings` | Einstellungen von Bambu Studio, für alle Teile oder pro Teil |
| `count` | Anzahl, Standard 1 |

Liegt Bambu Studio woanders, setzt du die Umgebungsvariablen `BAMBU_STUDIO` (Programmdatei) und `BAMBU_PROFILES` (Ordner mit `machine`, `process` und `filament`).

</details>

## 🔒 MakerWorld Exklusiv

> [!IMPORTANT]
> Solange ein Modell exklusiv ist, darf es auf keiner anderen Seite stehen, auch nicht auf Printables. Ganz oder teilweise mit KI erzeugte Modelle sind ausgeschlossen.

Dauer, Voraussetzungen und ausgeschlossene Modelle stehen in [EXKLUSIV.md](EXKLUSIV.md).

## 👩‍💻 Für Entwickler

<details>
<summary>Dateien und Tests <i>(aufklappen)</i></summary>

```
SKILL.md              Anleitung, nach der Claude arbeitet
build.py              prüft die Texte und baut die Kopierseite
make_3mf.py           baut und sliced das 3MF mit Bambu Studio
EXKLUSIV.md           Regeln für MakerWorld Exklusiv (EXCLUSIVE.md: Englisch)
CATEGORIES.md         Kategorien von MakerWorld, Deutsch und Englisch
example/              Beispieltexte und Beispiel für eine Job-Datei
docs/                 Banner und Screenshots
test_model_page.py    Tests, brauchen kein Bambu Studio
```

```bash
python -m unittest
```

</details>

## 📄 Lizenz

[MIT](LICENSE). Kein offizielles Projekt von Bambu Lab, MakerWorld, Printables oder SolidCraft.
