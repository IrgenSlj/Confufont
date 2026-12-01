# Contributing to Confufont

Thanks for being here! 🎉 Confu is a typeface that anyone can help finish, from first-time doodlers to professional type designers. This page shows you how.

**The short version:** pick something from the [progress board](GLYPHS.md), say hi in an issue, draw it, and we'll help you get it into the font.

## Ways to help

| What | Skills needed | Start here |
| --- | --- | --- |
| Draw a missing character | Drawing, any app or paper | [Progress board](GLYPHS.md), then an [Adopt a glyph](../../issues/new?template=adopt-a-glyph.md) issue |
| Design real small caps | Some type design | [Small caps proposal](../../issues/new?template=small-caps-proposal.md) |
| Bring Confu to your alphabet (Chinese, Korean, Cyrillic, Greek, Japanese…) | You read the script natively | [ALPHABETS.md](ALPHABETS.md), then a [new alphabet](../../issues/new?template=new-script.md) issue |
| Show your work | Making things | [Showcase](SHOWCASE.md) |
| Improve the tools | Python or web | Issues labelled `tools` |
| Spot a problem | Eyes | [Bug report](../../issues/new?template=bug-report.md) |

Always open or join an issue before you start drawing, so two people don't draw the same letter.

## Three ways to draw a letter

### 1. On paper (no tools)

Print the [grid template](documentation/templates/confu-grid-A4.pdf). Sketch your letters in the squares with a dark pen, take a straight-on photo, and attach it to your issue. A maintainer or another contributor will redraw it cleanly and credit you.

### 2. In any design app (recommended)

1. Open the template in your app: [SVG](documentation/templates/confu-grid-A4.svg) for Illustrator, Affinity, Inkscape (free) or Figma, or [PNG](documentation/templates/confu-grid-A4.png) for Procreate.
2. Draw each character in solid black inside a square. The square is the cap height. Use the guides: one-third lines for stems, the circle for curves.
3. Draw the **upright** version, then the **soft** version (same letter, rounded corners) on a second sheet.
4. Hide nothing; the light-blue guides are ignored automatically. Export each sheet as a **PNG at 300 dpi** (4961 × 3508 px).
5. Import the sheets, listing what's in each cell in reading order:

   ```sh
   python3 scripts/import_sheet.py upright.png --master Bold --chars "Ç Ë É Ö Ü"
   python3 scripts/import_sheet.py soft.png --master BoldItalic --chars "Ç Ë É Ö Ü"
   ```

   Drawing Chinese, Japanese or Korean? Add `--em` so each square becomes the full em box instead of the cap height:

   ```sh
   python3 scripts/import_sheet.py hangul.png --master Bold --em --chars "ㄱ ㄴ ㄷ ㄹ ㅁ ㅂ"
   ```

   Or attach the PNGs to your issue and a maintainer will import them for you.

The importer traces your shapes at sub-pixel precision, restores sharp corners and turns faceted curves into true circles. It sets the spacing, names the glyphs and adds their Unicode values.

### 3. In a font editor

Open `sources/Confu-Bold.ufo` and `sources/Confu-BoldItalic.ufo` in a UFO editor:

- [Fontra](https://fontra.xyz): free, in the browser or as an app
- [FontForge](https://fontforge.org): free, desktop
- [Glyphs](https://glyphsapp.com) or [RoboFont](https://robofont.com): paid, macOS

Add the glyph with its standard name (`Edieresis`, `uni0416`) and Unicode value, and draw it in both masters with 60 units of space on each side. Accented letters can be built from components (the base letter plus a mark glyph); the build flattens them.

## Your first glyph: a free win

Fourteen Greek capitals and eleven Cyrillic capitals look exactly like Latin ones: Greek `Α Β Ε Ζ Η Ι Κ Μ Ν Ο Ρ Τ Υ Χ`, Cyrillic `А В Е К М Н О Р С Т Х`. In a font editor, add the glyph (for example `Alpha`, U+0391) with a component pointing to the Latin letter (`A`). It takes minutes, and it puts real coverage on the progress board.

## The design rules

These keep Confu looking like one typeface, whoever draws it. Measurements are in font units (1000 per em).

| | |
| --- | --- |
| Cap height | 720, sitting on the baseline at 0 |
| Cell | Most capitals are 720 wide: a square |
| Stems and bars | 240, one third of the cap height |
| Curves | Half circles (radius 360) or quarter-radius lobes (180) |
| Counters | Capitals have no closed counters. Open them as a notch or wedge from an edge |
| Side bearings | 60 on each side |
| Below the baseline | Comma and brackets drop to about −120 |
| Soft cut | Same skeleton as the upright, with small rounded corners |

Look at the neighbours before you draw: B, P and R share a lobe; C, D, O and U share a half circle. When a rule fights legibility, legibility wins. Explain your choice in the pull request.

### Real small caps

Lowercase now gives the capitals at 80 %, which makes their stems thinner. Proper small caps keep the stem at about 220–240 units and sit at a height of about 576. Draw them as `a.sc` to `z.sc` (no Unicode value needed); the build uses your drawing instead of the scaled one.

## Build and check

```sh
python3 -m pip install -r scripts/requirements.txt
make          # build fonts/ and validate them
make board    # update GLYPHS.md
```

`scripts/check.py` runs the OpenType Sanitizer (what Chrome and Firefox use for web fonts) and checks the naming. GitHub runs the same checks on every pull request, so don't worry if you can't run them locally.

## Pull requests

- One purpose per pull request: a set of related glyphs, one fix or one tool change.
- Include the rebuilt `fonts/` and the updated `GLYPHS.md` if you can (or ask, and a maintainer will).
- Add yourself to `CONTRIBUTORS.txt` and a line to `CHANGELOG.md`.
- Your contribution is released under the [SIL Open Font License 1.1](OFL.txt), as part of the Confu family. You keep the credit; the project can ship it.
- Only submit drawings you made yourself. Don't trace or copy outlines from other fonts.

## About the name

"Confu" is a **Reserved Font Name** under the OFL. Work contributed to this repo ships as Confu, with your name in the credits. If you publish your own modified version somewhere else, it needs a different name, or [ask](../../issues/new) first. This keeps one official Confu that everyone's letters end up in.

## Credit

Every contributor goes into `CONTRIBUTORS.txt` and the release notes of the version their work ships in. Script ambassadors are named on the progress board next to their alphabet.

## Be kind

Confu welcomes beginners and young contributors. Read the [Code of Conduct](CODE_OF_CONDUCT.md). Don't post personal details such as your age, school or address in issues.

## Releases (maintainers)

Bump `versionMinor` in both UFOs' `fontinfo.plist`, update `CHANGELOG.md`, and push a tag:

```sh
git tag v1.001 && git push origin v1.001
```

GitHub Actions builds the fonts and publishes `Confu-<version>.zip` on the Releases page.
