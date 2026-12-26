<p align="center">
  <img src="docs/banner.en.svg" alt="Model Page – model pages for MakerWorld and Printables" width="100%">
</p>

<p align="center">
  <b>Send pictures of your 3D model, get a finished model page – in German and English.</b><br>
  A skill for <a href="https://claude.com/claude-code">Claude Code</a>: description, tags, copy page and, if you want, a sliced 3MF.
</p>

<p align="center">
  <a href="#-get-started"><b>▶ Install and start with /model-page</b></a><br>
  🇩🇪 <a href="README.md">Deutsche Version</a>
</p>

> [!WARNING]
> **Vibe-coded:** This project was made with AI support (Claude), step by step in a conversation.
> Automatic tests run on every push, but it **may still contain errors**. Read the texts and open the 3MF in Bambu Studio before you publish anything.
> Please report errors and ideas as an [issue](https://github.com/Barry2040/model-page/issues).

<p align="center">
  <img src="docs/screenshot.en.png" alt="The copy page: title, summary, tags and description with copy buttons and counters" width="100%">
</p>

---

## ✨ Features

| | |
|---|---|
| 📸 **From pictures or CAD** | Send pictures, or call the skill right after building in SolidCraft. It asks for missing facts instead of inventing them |
| 🌍 **Two languages** | German and English description with the same structure |
| 📋 **Copy page** | One HTML file with copy buttons. Headings, lists and bold text survive the copy. Works offline |
| 🔢 **Counters** | Show how much room is left for title, summary and tags. If something is too long, you get an error message |
| 🏷️ **Tags for both sites** | Printables: all in one field, separated by spaces. MakerWorld: one button per tag |
| 🖨️ **Sliced 3MF** | *Optional.* One plate per material, settings per part, arranged and sliced with Bambu Studio. You choose from the printers selected in your Bambu Studio |
| 🗂️ **Category** | Suggests the matching MakerWorld category, checked against the [category list](CATEGORIES.md) |
| 🚀 **Boost text** | A text that fits the model for the "Boost Me" box on MakerWorld |
| 🧾 **Print profile texts** | A title and a description of its own for every print profile on MakerWorld, also with copy buttons |
| 🔒 **Exclusive notes** | Explain what MakerWorld's exclusive programs allow if you also want to upload to other sites |
| 🙈 **Eye on private things** | The skill looks for rooms, faces and addresses in your pictures and tells you about them |

The skill does not upload anything. You do that yourself.

## 🚀 Get started

| You need | For |
|---|---|
| [Claude Code](https://claude.com/claude-code) | the skill |
| Python 3.9 or newer | the copy page, no extra packages |
| Bambu Studio | the 3MF only |

**1. Install** (PowerShell, macOS or Linux terminal):

```bash
git clone https://github.com/Barry2040/model-page.git ~/.claude/skills/model-page
```

**2. Start:** Type `/model-page` in Claude Code and add your pictures.

**3. Upload:** Open `Upload/Texte_zum_Kopieren.html`, copy the fields and paste them on the site.

> [!TIP]
> Put your own defaults, such as your printer, into a file called `LOCAL.md` in the skill folder. Git ignores it, so it stays on your computer.
> Example: `- Printer for the 3MF: Bambu Lab A1 0.4 nozzle.`

## 📦 What you get

| In the folder `Upload` | Content |
|---|---|
| `Beschreibung_DE.md`, `Description_EN.md` | the texts |
| `Texte_zum_Kopieren.html` | the copy page |
| STEP files | the parts for editing, if the model exists as CAD |
| 3MF | *optional*, sliced |

## 🖨️ 3MF with Bambu Studio

> [!NOTE]
> Tested on Windows 11 with Bambu Studio 2.9.1 and the profiles for the Bambu Lab A2L and A1. No test print was made. Printers with two nozzles are not supported. macOS and Linux are untested.

<details>
<summary>Use the scripts without Claude <i>(expand)</i></summary>

```bash
python build.py example
python make_3mf.py --printers
python make_3mf.py --profiles "Bambu Lab A1 0.4 nozzle"
python make_3mf.py job.json preview
```

| Command | What it does |
|---|---|
| `build.py <folder>` | builds the copy page from the two text files. Example texts are in [`example/`](example) |
| `make_3mf.py --printers` | lists the printers selected in Bambu Studio |
| `make_3mf.py --profiles "<printer>"` | lists matching process and filament profiles |
| `make_3mf.py job.json <folder>` | builds and slices the 3MF, preview pictures go into the folder |

The job file looks like [`example/job.json`](example/job.json). The STL files in it are example names only. Your STLs must already be in print orientation.

| Field | Meaning |
|---|---|
| `printer`, `process`, `filament` | Bambu Studio system profile names |
| `bed` | build plate, for example `Textured PEI Plate` |
| `settings` | Bambu Studio settings, for all parts or for one part |
| `count` | number of copies, default 1 |

If Bambu Studio is installed elsewhere, set the environment variables `BAMBU_STUDIO` (program file) and `BAMBU_PROFILES` (folder with `machine`, `process` and `filament`).

</details>

## 🔒 MakerWorld exclusive

> [!IMPORTANT]
> While a model is exclusive, it must not be on any other site, including Printables. Models generated in whole or in part with AI are excluded.

Duration, requirements and excluded models are listed in [EXCLUSIVE.md](EXCLUSIVE.md).

## 👩‍💻 For developers

<details>
<summary>Files and tests <i>(expand)</i></summary>

```
SKILL.md              instructions Claude follows
build.py              checks the texts and builds the copy page
make_3mf.py           builds and slices the 3MF with Bambu Studio
EXCLUSIVE.md          rules for MakerWorld exclusive (EXKLUSIV.md: German)
CATEGORIES.md         MakerWorld categories, German and English
example/              example texts and an example job file
docs/                 banners and screenshots
test_model_page.py    tests, no Bambu Studio needed
```

```bash
python -m unittest
```

</details>

## 📄 License

[MIT](LICENSE). Not an official project of Bambu Lab, MakerWorld, Printables or SolidCraft.
