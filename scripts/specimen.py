#!/usr/bin/env python3
"""Render the README specimen images from the built fonts.

    python scripts/build.py && python scripts/specimen.py

Writes documentation/images/*.png. Labels use Inter if installed, else DejaVu Sans.
Kerning shows only when Pillow has libraqm (most desktop installs do).
"""
import os

from PIL import Image, ImageDraw, ImageFont, features

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "fonts", "otf")
OUT = os.path.join(ROOT, "documentation", "images")
os.makedirs(OUT, exist_ok=True)

PAPER, INK, SOFT, RED, NIGHT = "#F5F4EF", "#141416", "#5E5E63", "#B3412E", "#141416"
LAYOUT = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC
W = 2400
STYLE_FILES = {"Regular": "Confu-Regular.otf", "Italic": "Confu-Italic.otf",
               "Bold": "Confu-Bold.otf", "Bold Italic": "Confu-BoldItalic.otf"}


def confu(style, size):
    return ImageFont.truetype(os.path.join(FONTS, STYLE_FILES[style]), size, layout_engine=LAYOUT)


def label(size, bold=False):
    names = (["Inter-SemiBold.otf", "Inter-Bold.otf"] if bold else ["Inter-Regular.otf"]) + \
            (["DejaVuSans-Bold.ttf"] if bold else ["DejaVuSans.ttf"])
    for d in ["/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/dejavu",
              "/Library/Fonts", os.path.expanduser("~/Library/Fonts"), "C:/Windows/Fonts"]:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def text(d, xy, s, font, fill, anchor="ls", spacing=0):
    kw = {"features": ["kern"]} if LAYOUT == ImageFont.Layout.RAQM else {}
    d.text(xy, s, font=font, fill=fill, anchor=anchor, **kw)


def width(s, font):
    kw = {"features": ["kern"]} if LAYOUT == ImageFont.Layout.RAQM else {}
    return font.getlength(s, **kw)


def eyebrow(d, xy, s, fill=RED):
    f = label(28, bold=True)
    x, y = xy
    for ch in s.upper():
        d.text((x, y), ch, font=f, fill=fill, anchor="ls")
        x += f.getlength(ch) + 4


def fit(s, style, size, maxw):
    """Largest size <= size at which s fits in maxw."""
    while size > 12 and width(s, confu(style, size)) > maxw:
        size -= 4
    return confu(style, size)


def save(im, name):
    im.save(os.path.join(OUT, name), optimize=True)
    print("wrote", name, im.size)


def hero():
    im = Image.new("RGB", (W, 1100), PAPER)
    d = ImageDraw.Draw(im)
    eyebrow(d, (120, 150), "Typeface · Four styles · Open source")
    f = confu("Bold", 560)
    t = "CONFU"
    text(d, ((W - width(t, f)) / 2, 760), t, f, INK)
    text(d, (120, 980), "A geometric display typeface by Irgen Salianji", label(44), INK)
    s = "SIL Open Font License 1.1"
    text(d, (W - 120 - width(s, label(32)), 980), s, label(32), SOFT)
    save(im, "hero.png")
    return im


def styles():
    im = Image.new("RGB", (W, 1240), NIGHT)
    d = ImageDraw.Draw(im)
    eyebrow(d, (120, 140), "The family", "#E58A72")
    text(d, (120, 240), "Four styles, one skeleton", confu("Bold", 72), PAPER)
    cells = [("Regular", "Regular · outline"), ("Italic", "Italic · outline, soft corners"),
             ("Bold", "Bold · solid"), ("Bold Italic", "Bold Italic · solid, soft corners")]
    cw, ch, gap = (W - 240 - 32) // 2, 400, 32
    for i, (st, lab) in enumerate(cells):
        x = 120 + (i % 2) * (cw + gap)
        y = 320 + (i // 2) * (ch + gap)
        d.rectangle([x, y, x + cw, y + ch], outline="#3A3A3E", width=3)
        text(d, (x + 56, y + 250), "Confu", confu(st, 210), PAPER)
        text(d, (x + 56, y + ch - 48), lab, label(32), "#A9A7A0")
    save(im, "styles.png")
    return im


def charset():
    im = Image.new("RGB", (W, 1560), PAPER)
    d = ImageDraw.Draw(im)
    eyebrow(d, (120, 140), "Character set")
    f = confu("Bold", 200)
    text(d, (120, 400), "ABCDEFGHIJKLM", f, INK)
    text(d, (120, 640), "NOPQRSTUVWXYZ", f, INK)
    text(d, (120, 800), "abcdefghijklmnopqrstuvwxyz", confu("Bold", 100), "#4A4A4F")
    text(d, (120, 1080), "0123456789", f, INK)
    signs = ". , : ; ! ? ’ + - = < > % * # ^ ( ) [ ] / \\"
    text(d, (120, 1290), signs, fit(signs, "Bold", 104, W - 240), INK)
    text(d, (120, 1440), "Capitals, small caps (type lowercase), figures and signs. All shown in Bold.", label(32), SOFT)
    save(im, "charset.png")
    return im


def italic():
    im = Image.new("RGB", (W, 1000), "#EAE7DF")
    d = ImageDraw.Draw(im)
    eyebrow(d, (120, 140), "The italic")
    text(d, (120, 240), "The italic is the soft cut", confu("Bold", 72), INK)
    for i, (st, lab) in enumerate([("Bold", "BOLD"), ("Bold Italic", "BOLD ITALIC")]):
        y = 520 + i * 300
        text(d, (120, y - 90), lab, label(28, bold=True), SOFT)
        size = max(fit("AEMRZ GJL", "Bold", 260, W - 640).size, fit("AEMRZ GJL", "Bold Italic", 260, W - 640).size) and \
            min(fit("AEMRZ GJL", "Bold", 260, W - 640).size, fit("AEMRZ GJL", "Bold Italic", 260, W - 640).size)
        text(d, (520, y), "AEMRZ GJL", confu(st, size), INK)
    save(im, "italic.png")


def construction():
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import RecordingPen
    im = Image.new("RGB", (W, 1240), PAPER)
    d = ImageDraw.Draw(im)
    eyebrow(d, (120, 140), "The system")
    text(d, (120, 240), "One square, three measures", confu("Bold", 72), INK)
    # draw the P from the Bold font on its grid
    tt = TTFont(os.path.join(FONTS, "Confu-Bold.otf"))
    gs = tt.getGlyphSet()
    rec = RecordingPen()
    gs["P"].draw(rec)
    s, ox, oy = 1.0, 160, 1080          # 720 units -> 720 px, baseline at y=1080
    xmin = 60
    poly, polys, cur = [], [], None
    import numpy as np
    for o, a in rec.value:
        if o == "moveTo":
            poly = [a[0]]; cur = a[0]
        elif o == "lineTo":
            poly.append(a[0]); cur = a[0]
        elif o == "curveTo":
            p0 = cur; p1, p2, p3 = a
            for t in np.linspace(0, 1, 24)[1:]:
                mt = 1 - t
                poly.append((mt**3*p0[0]+3*mt*mt*t*p1[0]+3*mt*t*t*p2[0]+t**3*p3[0],
                             mt**3*p0[1]+3*mt*mt*t*p1[1]+3*mt*t*t*p2[1]+t**3*p3[1]))
            cur = p3
        elif o == "closePath":
            polys.append(poly); poly = []
    for pl in polys:
        d.polygon([(ox + (x - xmin) * s, oy - y * s) for x, y in pl], fill=INK)
    for v in (0, 240, 480, 720):
        d.line([(ox + v, oy - 760), (ox + v, oy + 40)], fill=RED, width=3)
        d.line([(ox - 40, oy - v), (ox + 760, oy - v)], fill=RED, width=3)
    for x in range(ox - 40, ox + 760, 24):
        d.line([(x, oy - 360), (x + 12, oy - 360)], fill=RED, width=3)
    d.arc([ox + 360, oy - 720, ox + 720, oy - 360], 0, 360, fill=RED, width=4)
    rules = [("Square", "Most capitals are as wide as they are tall."),
             ("One third", "Stems and bars are a third of the cap height."),
             ("Half and quarter", "Bowls are half circles; lobes have a quarter radius."),
             ("Solid", "No capital has a closed counter: you read the outline.")]
    for i, (h, b) in enumerate(rules):
        y = 470 + i * 170
        text(d, (1100, y), h, confu("Bold", 60), INK)
        text(d, (1100, y + 64), b, label(36), "#4A4A4F")
    save(im, "construction.png")


def colour():
    im = Image.new("RGB", (W, 1100), PAPER)
    d = ImageDraw.Draw(im)
    eyebrow(d, (120, 140), "In use")
    text(d, (120, 240), "Confu in colour", confu("Bold", 72), INK)
    tiles = [("#D8A23E", INK, "Bold", "Beton"), ("#2D4A9A", PAPER, "Regular", "Pilotis"),
             ("#93AB8E", INK, "Bold Italic", "Rampe"), ("#B3412E", PAPER, "Italic", "Soleil"),
             ("#A9C5D8", INK, "Bold", "Toit"), ("#4B3325", PAPER, "Regular", "Ville")]
    tw, th, gap = (W - 240 - 2 * 32) // 3, 340, 32
    for i, (bg, fg, st, word) in enumerate(tiles):
        x = 120 + (i % 3) * (tw + gap)
        y = 320 + (i // 3) * (th + gap)
        d.rectangle([x, y, x + tw, y + th], fill=bg)
        text(d, (x + 48, y + 170), word, confu(st, 140), fg)
        text(d, (x + 48, y + th - 44), f"{st} on colour", label(30), fg)
    save(im, "colour.png")


def waterfall():
    im = Image.new("RGB", (W, 1240), PAPER)
    d = ImageDraw.Draw(im)
    eyebrow(d, (120, 140), "Sizes")
    y = 200
    for size in (32, 48, 72, 108, 160, 216):
        y += int(size * 1.08) + 40
        t = "Villa Savoye 1931" if size < 200 else "Savoye 1931"
        text(d, (120, y), t, confu("Bold", size), INK)
        text(d, (W - 120 - width(f"{size} px", label(28)), y), f"{size} px", label(28), SOFT)
    save(im, "waterfall.png")


def sheet(parts):
    h = sum(p.height for p in parts)
    im = Image.new("RGB", (W, h), PAPER)
    y = 0
    for p in parts:
        im.paste(p, (0, y))
        y += p.height
    save(im, "specimen-sheet.png")


if __name__ == "__main__":
    a = hero(); b = styles(); c = charset()
    italic(); construction(); colour(); waterfall()
    sheet([a, b, c])
