#!/usr/bin/env python3
"""Build the Confu family from its UFO masters.

    python scripts/build.py            # fonts/otf, fonts/webfonts
    python scripts/build.py --zip      # ...and dist/Confu-<version>.zip

Masters (sources/):
    Confu-Bold.ufo        upright drawings, solid
    Confu-BoldItalic.ufo  soft-cornered drawings, solid

Generated here, never drawn by hand:
    Regular / Italic      the masters as a constant-width outline, drawn inside the edge
    small caps (a-z)      the capitals at SC_SCALE, mapped to lowercase
    placeholder mapping   every code point in COVERAGE that has no drawing yet
    kerning               measured from the shapes (see kerning())
"""
import argparse
import os
import shutil
import zipfile

import numpy as np
import pathops
import ufoLib2
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sources")

# ------------------------------------------------------------------ design constants
CAP = 720            # cap height (units per em: 1000)
SB_SC = 50           # side bearing of small caps
SC_SCALE = 0.80      # small caps = capitals at 80 %
LINE = 36            # outline weight of Regular / Italic, drawn inside the edge
SPACE = 360          # word space
ASC, DESC = 900, -260

STYLES = [  # (master, style name, weight, italic, outline)
    ("Confu-Bold.ufo", "Regular", 400, False, True),
    ("Confu-BoldItalic.ufo", "Italic", 400, True, True),
    ("Confu-Bold.ufo", "Bold", 700, False, False),
    ("Confu-BoldItalic.ufo", "Bold Italic", 700, True, False),
]

# Code points Confu answers for. Anything here without a drawing shows the placeholder block,
# so gaps stay visible instead of falling back to another font.
COVERAGE = (list(range(0x21, 0x7F)) + list(range(0xA1, 0x100)) +
            [0x131, 0x152, 0x153, 0x160, 0x161, 0x178, 0x17D, 0x17E,
             0x2010, 0x2011, 0x2013, 0x2014, 0x2018, 0x2019, 0x201A, 0x201C, 0x201D, 0x201E,
             0x2022, 0x2026, 0x2039, 0x203A, 0x20AC, 0x2122, 0x2212])
CAPS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ------------------------------------------------------------------ geometry helpers
def glyph_path(font, name):
    rec = DecomposingRecordingPen(font)
    font[name].draw(rec)
    p = pathops.Path()
    rec.replay(p.getPen())
    return pathops.simplify(p, fix_winding=True, keep_starting_points=False)


def xf(p, fn):
    out = pathops.Path()
    pen = out.getPen()
    rec = RecordingPen()
    p.draw(rec)
    for op_, args in rec.value:
        getattr(pen, op_)(*[fn(*q) for q in args])
    return out


def bounds(p):
    b = BoundsPen(None)
    p.draw(b)
    return b.bounds


def place(p, sb):
    x0, _, x1, _ = bounds(p)
    return xf(p, lambda x, y: (round(x - x0 + sb), round(y))), round(x1 - x0 + 2 * sb)


def outline(p, w=LINE):
    """Constant-width line drawn inside the shape's edge (keeps widths identical to the solid style)."""
    s = pathops.Path()
    p.draw(s.getPen())
    s.stroke(2 * w, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 12)
    s.convertConicsToQuads(0.25)
    s = pathops.simplify(s, fix_winding=True)
    return pathops.op(p, s, pathops.PathOp.INTERSECTION)


def contours_of(p):
    rec = RecordingPen()
    p.draw(rec)
    cs, cur = [], []
    for o, a in rec.value:
        cur.append((o, a))
        if o in ("closePath", "endPath"):
            cs.append(cur)
            cur = []
    return cs


def draw_ps(p, pen):
    """PostScript orientation: outer contours counter-clockwise."""
    if not len(list(p)):
        return
    q = pathops.simplify(p, fix_winding=True, keep_starting_points=False)
    cs = contours_of(q)
    areas = []
    for c in cs:
        ap = AreaPen()
        for o, a in c:
            getattr(ap, o)(*a)
        areas.append(ap.value)
    big = max(range(len(cs)), key=lambda i: abs(areas[i]))
    tgt = pen if areas[big] > 0 else ReverseContourPen(pen)
    for c in cs:
        for o, a in c:
            getattr(tgt, o)(*a)


# ------------------------------------------------------------------ kerning
def profile(p, adv):
    """Left / right ink edge of a glyph, every 10 units up the cap height."""
    S = 0.25
    W = int(adv * S) + 8
    H = int(1100 * S)
    im = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(im)
    rec = RecordingPen()
    p.draw(rec)
    poly, cur = [], None
    for o, a in rec.value:
        if o == "moveTo":
            poly = [a[0]]
            cur = a[0]
        elif o == "lineTo":
            poly.append(a[0])
            cur = a[0]
        elif o in ("curveTo", "qCurveTo"):
            pts = [cur] + list(a)
            for t in np.linspace(0, 1, 16)[1:]:
                q = pts
                while len(q) > 1:
                    q = [((1 - t) * q[k][0] + t * q[k + 1][0], (1 - t) * q[k][1] + t * q[k + 1][1]) for k in range(len(q) - 1)]
                poly.append(q[0])
            cur = a[-1]
        elif o == "closePath":
            if len(poly) > 2:
                dr.polygon([(x * S + 4, (900 - y) * S) for x, y in poly], fill=255)
            poly = []
    a = np.array(im) > 127
    L, R = [], []
    for y in range(0, CAP, 10):
        xs = np.where(a[int((900 - y - 5) * S)])[0]
        L.append((xs[0] - 4) / S if len(xs) else None)
        R.append((xs[-1] + 1 - 4) / S if len(xs) else None)
    return L, R


def kerning(fills, sb):
    """Half-way optical kerning: each pair moves halfway toward the white of two flat stems,
    never closer than 3/4 of that gap at its tightest point. Figures stay unkerned (tabular)."""
    figs = {"zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"}
    names = [n for n in list(CAPS) + [c.lower() + ".sc" for c in CAPS] + sorted(figs) +
             ["period", "comma", "hyphen", "quotesingle", "colon", "semicolon"] if n in fills]
    prof = {n: profile(*fills[n]) for n in names}
    pairs = []
    for a in names:
        _, Ra = prof[a]
        adv_a = fills[a][1]
        for b in names:
            if a in figs and b in figs:
                continue
            Lb, _ = prof[b]
            gaps = [(adv_a - Ra[k]) + Lb[k] for k in range(len(Ra)) if Ra[k] is not None and Lb[k] is not None]
            if len(gaps) < 3:
                continue
            ref = (SB_SC if a.endswith(".sc") else sb) + (SB_SC if b.endswith(".sc") else sb)
            k = -0.5 * (float(np.mean(gaps)) - ref)
            k = max(k, -(float(np.min(gaps)) - 0.75 * ref))
            k = int(round(k / 10.0) * 10)
            if k <= -20:
                pairs.append((a, b, k))
    return pairs


# ------------------------------------------------------------------ build one style
def build_style(master, style, weight, italic, outlined, out_dir):
    ufo = ufoLib2.Font.open(os.path.join(SRC, master))
    info = ufo.info
    version = f"{info.versionMajor}.{info.versionMinor:03d}"
    order_src = [n for n in ufo.lib.get("public.glyphOrder", list(ufo.keys())) if n in ufo]
    sb = round(bounds(glyph_path(ufo, "A"))[0]) if "A" in ufo else 60

    fills = {}
    for name in order_src:
        fills[name] = (glyph_path(ufo, name), ufo[name].width)
    for c in CAPS:
        sc = c.lower() + ".sc"
        if sc in ufo:                      # a drawn small cap (contributed design) wins
            continue
        if c in ufo:                       # otherwise: the capital at SC_SCALE
            fills[sc] = place(xf(fills[c][0], lambda x, y: (x * SC_SCALE, y * SC_SCALE)), SB_SC)
    fills[".notdef"] = fills["placeholder"]
    kerns = kerning(fills, sb)

    glyphs = {n: ((outline(p) if outlined else p), adv) for n, (p, adv) in fills.items()}
    glyphs["space"] = (pathops.Path(), SPACE)
    order = [".notdef", "space"] + [n for n in glyphs if n not in (".notdef", "space")]

    cmap = {0x20: "space", 0xA0: "space"}
    for name in order_src:
        for u in ufo[name].unicodes:
            cmap[u] = name
    for c in CAPS:
        if c.lower() + ".sc" in fills:
            cmap.setdefault(ord(c.lower()), c.lower() + ".sc")   # a drawn lowercase glyph keeps its own code point
    for u in COVERAGE:
        cmap.setdefault(u, "placeholder")

    charstrings, metrics = {}, {}
    for n in order:
        p, adv = glyphs[n]
        pen = T2CharStringPen(adv, None)
        draw_ps(p, pen)
        charstrings[n] = pen.getCharString()
        b = bounds(p) if len(list(p)) else None
        metrics[n] = (adv, int(b[0]) if b else 0)

    ps = "Confu-" + style.replace(" ", "")
    full = "Confu " + style
    fb = FontBuilder(info.unitsPerEm, isTTF=False)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupCFF(ps, {"FullName": full, "FamilyName": "Confu", "Weight": "Bold" if weight == 700 else "Regular",
                     "version": version, "Notice": f"Confu by {info.openTypeNameDesigner}. SIL Open Font License 1.1.",
                     "Copyright": info.copyright}, charstrings, {})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
    fb.setupNameTable({
        "familyName": "Confu", "styleName": style, "fullName": full, "psName": ps,
        "copyright": info.copyright, "version": f"Version {version}",
        "uniqueFontIdentifier": f"{version};CNFU;{ps}",
        "designer": info.openTypeNameDesigner, "manufacturer": info.openTypeNameManufacturer,
        "designerURL": info.openTypeNameDesignerURL or "", "vendorURL": info.openTypeNameManufacturerURL or "",
        "description": info.openTypeNameDescription,
        "licenseDescription": info.openTypeNameLicense, "licenseInfoURL": info.openTypeNameLicenseURL,
    })
    fs_sel = (1 if italic else 0) | (1 << 5 if weight == 700 else 0) | (1 << 6 if (weight == 400 and not italic) else 0) | (1 << 7)
    fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=-DESC,
                sxHeight=int(CAP * SC_SCALE), sCapHeight=CAP, achVendID=info.openTypeOS2VendorID or "NONE",
                fsType=0, usWeightClass=weight, fsSelection=fs_sel, version=4)
    fb.setupPost(italicAngle=0)
    os2 = fb.font["OS/2"]
    os2.recalcUnicodeRanges(fb.font)      # Cyrillic, Greek, CJK... as contributors add them
    if hasattr(os2, "recalcCodePageRanges"):
        os2.recalcCodePageRanges(fb.font)
    fb.font["head"].macStyle = (1 if weight == 700 else 0) | (2 if italic else 0)
    fb.font["head"].fontRevision = float(version)

    fea = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "feature c2sc {"]
    fea += [f"  sub {c} by {c.lower()}.sc;" for c in CAPS if c in ufo and c.lower() + ".sc" in fills] + ["} c2sc;"]
    fea += ["feature kern {"] + [f"  pos {a} {b} {v};" for a, b, v in kerns] + ["} kern;"]
    addOpenTypeFeaturesFromString(fb.font, "\n".join(fea))

    otf = os.path.join(out_dir, "otf", ps + ".otf")
    woff2 = os.path.join(out_dir, "webfonts", ps + ".woff2")
    fb.font.save(otf)
    fb.font.flavor = "woff2"
    fb.font.save(woff2)
    print(f"{full:18s} {len(order)} glyphs, {len(cmap)} code points, {len(kerns)} kerning pairs")
    return version


CSS = """/* Confu {version} | SIL Open Font License 1.1 | one family, four styles */
@font-face {{ font-family: "Confu"; src: url("Confu-Regular.woff2") format("woff2"); font-weight: 400; font-style: normal; font-display: swap; }}
@font-face {{ font-family: "Confu"; src: url("Confu-Italic.woff2") format("woff2"); font-weight: 400; font-style: italic; font-display: swap; }}
@font-face {{ font-family: "Confu"; src: url("Confu-Bold.woff2") format("woff2"); font-weight: 700; font-style: normal; font-display: swap; }}
@font-face {{ font-family: "Confu"; src: url("Confu-BoldItalic.woff2") format("woff2"); font-weight: 700; font-style: italic; font-display: swap; }}
"""

INSTALL = """CONFU {version}
A geometric display typeface by Irgen Salianji. SIL Open Font License 1.1 (see OFL.txt).

INSTALL
  macOS    double-click each .otf in otf/ and press Install Font (or drag them into Font Book)
  Windows  select the four .otf files, right-click, Install (or Install for all users)
  Linux    copy the .otf files to ~/.local/share/fonts and run fc-cache -f
  Web      copy webfonts/ to your site, link confu.css, then use font-family: "Confu"

STYLES
  Regular      400  outline          Bold         700  solid
  Italic       400  outline, soft    Bold Italic  700  solid, soft

Type lowercase for small caps. Characters not drawn yet show as a black block.

Made something with Confu? Share it with #MadeWithConfu.
Want to draw a missing letter, small caps or your own alphabet (Chinese, Korean,
Cyrillic, Greek...)? Join in: https://github.com/IrgenSlj/Confufont
Try it in your browser: https://irgenslj.github.io/Confufont/

"Confu" is a Reserved Font Name. If you publish a changed version of these
fonts outside the Confufont project, give it a different name.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", action="store_true", help="also write dist/Confu-<version>.zip")
    args = ap.parse_args()
    out = os.path.join(ROOT, "fonts")
    for sub in ("otf", "webfonts"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    version = None
    for master, style, weight, italic, outlined in STYLES:
        version = build_style(master, style, weight, italic, outlined, out)
    with open(os.path.join(out, "webfonts", "confu.css"), "w") as f:
        f.write(CSS.format(version=version))
    site = os.path.join(ROOT, "docs", "fonts")             # the Playground (GitHub Pages) loads these
    os.makedirs(site, exist_ok=True)
    for fn in os.listdir(os.path.join(out, "webfonts")):
        shutil.copy2(os.path.join(out, "webfonts", fn), os.path.join(site, fn))
    if args.zip:
        dist = os.path.join(ROOT, "dist")
        os.makedirs(dist, exist_ok=True)
        name = f"Confu-{version}"
        path = os.path.join(dist, name + ".zip")
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for sub in ("otf", "webfonts"):
                for fn in sorted(os.listdir(os.path.join(out, sub))):
                    z.write(os.path.join(out, sub, fn), f"{name}/{sub}/{fn}")
            z.write(os.path.join(ROOT, "OFL.txt"), f"{name}/OFL.txt")
            if os.path.exists(os.path.join(ROOT, "FONTLOG.txt")):
                z.write(os.path.join(ROOT, "FONTLOG.txt"), f"{name}/FONTLOG.txt")
            z.writestr(f"{name}/INSTALL.txt", INSTALL.format(version=version))
            spec = os.path.join(ROOT, "documentation", "images", "specimen-sheet.png")
            if os.path.exists(spec):
                z.write(spec, f"{name}/Confu-specimen.png")
        print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
