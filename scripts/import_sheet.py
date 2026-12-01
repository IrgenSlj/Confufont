#!/usr/bin/env python3
"""Import a drawing sheet into a Confu master.

Draw on the grid template (documentation/templates/), in any app or on paper you scan
flat, then export or scan the page as a PNG at 300 dpi (4961 x 3508 px, A4 landscape).
Black shapes become glyphs; the light-blue guides are ignored.

    python scripts/import_sheet.py my-sheet.png --master Bold --chars "Ç Ë É Ö Ü"
    python scripts/import_sheet.py my-soft-sheet.png --master BoldItalic --chars "Ç Ë É Ö Ü"

--chars lists what is drawn in each cell, left to right, top to bottom (6 per row, 30 per
sheet). A single character means that character; a longer token is a glyph name, such as
a.sc for a drawn small cap; the word skip leaves a cell out.
Existing glyphs are kept unless you add --replace.

Chinese, Japanese and Korean characters fill the whole em square instead of the cap height.
Add --em and each grid square becomes a full 1000 x 1000 em box (from -120 to 880), with
a fixed 1000-unit advance and the drawing kept where you placed it inside the square:

    python scripts/import_sheet.py hangul.png --master Bold --em --chars "ㄱ ㄴ ㄷ ㄹ"
"""
import argparse
import os
import sys

import numpy as np
import pathops
import ufoLib2
from fontTools.agl import AGL2UV, UV2AGL
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from PIL import Image
from scipy import ndimage
from skimage import measure

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheetvector import DP_TOL, vectorize_contour  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Template geometry at 300 dpi (A4 landscape, 4961 x 3508 px)
REF_W = 4961.0
X0, PITCHX = 794.0, 550.75     # left edge of the first cell, column pitch
Y0, PITCHY = 257.0, 629.75     # top edge of the first row, row pitch
CAP_PX = 473.0                 # cell size = cap height
COLS, ROWS = 6, 5
CAP_UNITS = 720
SB = 60
EM_UNITS, EM_BOTTOM = 1000, -120   # --em: the square is the whole em box


def glyph_name(token):
    if len(token) == 1:
        cp = ord(token)
        return UV2AGL.get(cp, f"uni{cp:04X}" if cp <= 0xFFFF else f"u{cp:05X}"), [cp]
    if token.startswith("uni") and len(token) == 7:
        return token, [int(token[3:], 16)]
    if token in AGL2UV:
        return token, [AGL2UV[token]]
    return token, []


def import_sheet(png, master, tokens, replace, em=False):
    img = Image.open(png).convert("L")
    w, h = img.size
    if abs((w / h) - (REF_W / 3508.0)) > 0.01:
        sys.exit(f"{png}: expected an A4 landscape page (4961 x 3508 at 300 dpi), got {w} x {h}")
    k = w / REF_W
    x0, px, y0, py, cap = X0 * k, PITCHX * k, Y0 * k, PITCHY * k, CAP_PX * k
    s = (EM_UNITS if em else CAP_UNITS) / cap
    y_off = EM_BOTTOM if em else 0
    g = np.array(img).astype(np.float64)
    lab, _ = ndimage.label(g < 128)
    cells = {}
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        m = lab[sl] == i
        if m.sum() < 30 * k * k:
            continue
        cy, cx = ndimage.center_of_mass(m)
        col = int(round((cx + sl[1].start - x0 - cap / 2) / px))
        row = int(round((cy + sl[0].start - y0 - cap / 2) / py))
        cells.setdefault((row, col), []).append(i)

    path = os.path.join(ROOT, "sources", f"Confu-{master}.ufo")
    ufo = ufoLib2.Font.open(path)
    order = ufo.lib.setdefault("public.glyphOrder", list(ufo.keys()))
    done = []
    for idx, token in enumerate(tokens):
        if token == "skip":
            continue
        row, col = divmod(idx, COLS)
        name, unis = glyph_name(token)
        ids = cells.get((row, col))
        if not ids:
            print(f"  cell {idx + 1} ({token}): empty, skipped")
            continue
        if name in ufo and not replace:
            print(f"  {name}: already in {master}, skipped (use --replace)")
            continue
        mask = np.isin(lab, ids)
        ys, xs = np.where(mask)
        pad = 6
        ya, yb, xa, xb = ys.min() - pad, ys.max() + pad + 1, xs.min() - pad, xs.max() + pad + 1
        crop = g[ya:yb, xa:xb].copy()
        crop[~ndimage.binary_dilation(mask[ya:yb, xa:xb], iterations=3)] = 255.0
        crop = np.pad(crop, 2, constant_values=255.0)
        base, top = y0 + row * py + cap, y0 + row * py
        left = x0 + col * px
        p = pathops.Path()
        pen = p.getPen()
        for c in measure.find_contours(crop, 128.0):
            if len(c) < 8:
                continue
            P = np.c_[c[:, 1] + xa - 2 + 0.5, c[:, 0] + ya - 2 + 0.5]
            P = measure.approximate_polygon(P, DP_TOL)
            if np.allclose(P[0], P[-1]):
                P = P[:-1]
            cmds = vectorize_contour(P, base, top)
            if not cmds:
                continue
            if em:
                fu = lambda q: (round((q[0] - left) * s, 1), round((base - q[1]) * s + y_off, 1))
            else:
                fu = lambda q: (round(q[0] * s, 1), round((base - q[1]) * s, 1))
            for cmd in cmds:
                if cmd[0] == "M":
                    pen.moveTo(fu(cmd[1]))
                elif cmd[0] == "L":
                    pen.lineTo(fu(cmd[1]))
                else:
                    pen.curveTo(fu(cmd[1]), fu(cmd[2]), fu(cmd[3]))
            pen.closePath()
        p = pathops.simplify(p, fix_winding=True, keep_starting_points=False)
        b = BoundsPen(None)
        p.draw(b)
        bx0, _, bx1, _ = b.bounds
        rec = RecordingPen()
        p.draw(rec)
        if name in ufo:
            unis = sorted(set(unis) | set(ufo[name].unicodes))   # keep extra code points (e.g. hyphen = en dash)
            del ufo[name]
        glyph = ufo.newGlyph(name)
        out = glyph.getPen()
        dx = 0 if em else SB - bx0           # em: keep the position drawn in the square
        for op_, args in rec.value:
            getattr(out, op_)(*[(round(x + dx), round(y)) for x, y in args])
        glyph.width = EM_UNITS if em else round(bx1 - bx0 + 2 * SB)
        glyph.unicodes = unis
        if name not in order:
            order.append(name)
        done.append(name)
    ufo.save(path, overwrite=True)
    print(f"Imported into Confu-{master}.ufo: {' '.join(done) if done else 'nothing'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet", help="PNG of the filled-in grid template, 300 dpi")
    ap.add_argument("--master", required=True, choices=["Bold", "BoldItalic"],
                    help="Bold = upright drawings, BoldItalic = soft-cornered drawings")
    ap.add_argument("--chars", required=True, help="what each cell holds, space-separated, reading order")
    ap.add_argument("--replace", action="store_true", help="overwrite glyphs that already exist")
    ap.add_argument("--em", action="store_true",
                    help="each square is the full em box (Chinese, Japanese, Korean), not the cap height")
    a = ap.parse_args()
    tokens = a.chars.split()
    if len(tokens) > COLS * ROWS:
        sys.exit(f"a sheet holds {COLS * ROWS} cells; got {len(tokens)} tokens")
    import_sheet(a.sheet, a.master, tokens, a.replace, a.em)


if __name__ == "__main__":
    main()
