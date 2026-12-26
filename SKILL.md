---
name: model-page
description: Creates German and English model page texts for MakerWorld and Printables from pictures of a 3D model or from a model just built in SolidCraft, plus an HTML page with copy buttons and a sliced Bambu Studio 3MF. Use when the user sends photos or renders of a 3D model and wants a model description, upload texts, tags or a summary, or says "model page", "Modellseite" or "Modellbeschreibung".
---

# Model page

If `LOCAL.md` exists in this skill's folder, read it first: it holds the user's own defaults.

Input: pictures of the model, optionally a STEP or SolidCraft file and notes. Output: one `Upload` folder in the model's project folder.

## 1. Collect facts

- If the model was built in this session, use what is already known from it. If there are no pictures, make renders of the open SolidCraft design (assembled, front, parts) and save them in `Upload`.
- Look at every picture: what it is, what it is for, visible parts, material hints, how it is mounted, what is not part of the model.
- If a CAD file exists, take sizes, part count and names from it. Do not estimate sizes from pictures.
- Pictures do not show dimensions, material, print settings, load limits or whether it was test printed. Ask for what is missing and matters, all in one round. If the user does not know, leave it out. Never invent a value or claim a test that nobody reported.
- Mark print settings as a recommendation when they are yours.

## 2. Write both files

`Beschreibung_DE.md` and `Description_EN.md` in `Upload`, same sections in the same order:

```
# Title (max 50 characters)

**Kurzbeschreibung:** under 120 characters (English file: **Summary:**)

**Tags:** eight to ten (MakerWorld allows 10), comma separated, most important first

**Kategorie:** group > category from `CATEGORIES.md` (English file: **Category:**)

**Boost:** text for the "Boost Me" box on MakerWorld, one paragraph

---

Two or three sentences: problem and solution.

## Das kann er / Features
## Teile / Parts
## Remixen / Remixing
## Druckeinstellungen (Empfehlung) / Print settings (recommended)
## Montage / Assembly
## Bitte beachten / Please note
## Zu den Fotos / About the photos

---

# Title of print profile 1

Description of print profile 1

# Title of print profile 2

Description of print profile 2
```

- Leave out sections that have no content. Supported Markdown: `##`, `-`, `1.`, `**bold**`, tables (they become lists) and paragraphs.
- Plain, concrete wording, no advertising phrases. The English text is written naturally, not word for word.
- MakerWorld requires one category. Pick it from `CATEGORIES.md` by what people use the model for, not by its shape or how it was made. Prefer a specific category over "Other". Tell the user the choice with a one-line reason, and name a second one if it is close. For a model that is already online, compare it with the current category and say whether to change it.
- Boost text: two to four short sentences that fit this model, friendly and personal. Name what a boost helps with, invite people to post a make, and say thanks. Promise nothing in return and do not offer to trade boosts, MakerWorld penalizes that. Do not repeat the boost request in the description. Leave the line out only if the user does not want it.
- MakerWorld has its own title and description for every print profile. Write one block per profile after a second `---` line, in the same order in both files. Leave the second `---` out if there is no profile.
  - Title: what sets this profile apart (printer or size, number of plates, layer height), not the file name and not the model title again.
  - Description: two or three sentences or a short list with which printers it is for, what is on each plate, material and colors, supports, and what to watch out for. Take the values from the 3MF or the existing profile page. Do not repeat the model description.
- State how often each file must be printed.
- For accessories to a branded product, end with a line that it is unofficial.
- In the photo section, name edits to the pictures, differences from the released files and visible things that are not included.

## 3. Files and pictures

- Release files are STEP, not STL, unless the user says otherwise.
- Look at the pictures for private things: room, faces, addresses, labels, screens. Tell the user and offer to replace the background. Work locally, never send pictures to an outside service without a yes. Export edited pictures without EXIF.
- Suggest a cover picture. A real print photo in 4:3 works best.

## 4. 3MF for MakerWorld

Make a sliced 3MF with Bambu Studio. If Bambu Studio is not installed, skip this step and say so.

1. If the user has not already said so, ask whether they want a 3MF and for which printer. Get the choices with `python <this skill's folder>/make_3mf.py --printers`: it lists the printers selected in Bambu Studio. Offer them as a selection together with "No 3MF". Put the printer from `LOCAL.md` first, if there is one. With many entries, offer the 0.4 nozzle versions and name the other nozzle sizes in the question.
2. Export every part as STL in print orientation to a temporary folder.
3. Write a `job.json` like `example/job.json`: one plate per material, settings per part that match the print settings in the description. Use system filaments, not the user's own presets, because the file is public. Get the exact profile names with `make_3mf.py --profiles "<printer>"`. If the parts do not fit on one plate, split them over more plates.
4. Run `python <this skill's folder>/make_3mf.py job.json <preview folder>`. It arranges, slices and checks part count, position and errors.
5. Look at the preview pictures and the reported supports and warnings. Tell the user print time and weight per plate.
6. Check that the print profile block in both text files matches this 3MF.

## 5. Exclusive on MakerWorld or several sites

Read `EXCLUSIVE.md` (`EXKLUSIV.md` is the German version, change both together). Ask whether the model goes to several sites or into an exclusive program, unless the user has said so. If they want an exclusive program:

- Say that no other site is allowed during that time, including Printables and GitHub, and name the minimum time.
- Check the model against the excluded types and say plainly what does not fit. If an AI assistant built or helped build the model, including in this session, say that the agreement excludes AI-generated models and that they should ask MakerWorld first.
- Make sure that the remix text in the description matches the license.
- Do not promise that a model will be accepted. If the page is reachable, compare the rules with the current agreement.

## 6. Build and check

Run `python <this skill's folder>/build.py <Upload folder>`. It checks title and summary length and that both languages have the same structure, and it writes `Texte_zum_Kopieren.html` with one copy button per tag for MakerWorld (entered one by one with Enter) and a separate tag field for Printables (space separated, no hyphens or umlauts). Fix what it reports, then link the page to the user and name open facts. Do not upload or publish anything.
