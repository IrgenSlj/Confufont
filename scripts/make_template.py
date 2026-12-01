#!/usr/bin/env python3
"""Write the Confu drawing template (A4 landscape) as SVG, PNG (300 dpi) and PDF.

The guides are light blue and the labels light grey, so import_sheet.py ignores them:
anything darker than 50 % grey counts as drawing.
"""
import os
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "documentation", "templates")
W, H = 4961, 3508
X0, PX, Y0, PY, C = 794.0, 550.75, 257.0, 629.75, 473.0
GUIDE, FAINT, LABEL = "#9FC6E7", "#CFE2F3", "#B4BFCA"


def svg():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
         f'<text x="{X0}" y="150" font-family="Helvetica, Arial, sans-serif" font-size="44" fill="{LABEL}">'
         'CONFU GRID TEMPLATE · draw in solid black · each square is the cap height · stems one third · '
         'curves: half or quarter radius · export PNG 300 dpi (4961 × 3508)</text>']
    n = 0
    for r in range(5):
        for c in range(6):
            n += 1
            x, y = X0 + c * PX, Y0 + r * PY
            t = C / 3
            o.append(f'<circle cx="{x + C / 2}" cy="{y + C / 2}" r="{C / 2}" fill="none" stroke="{FAINT}" stroke-width="3" stroke-dasharray="10 10"/>')
            for k in (1, 2):
                o.append(f'<line x1="{x + k * t}" y1="{y}" x2="{x + k * t}" y2="{y + C}" stroke="{FAINT}" stroke-width="3"/>')
                o.append(f'<line x1="{x}" y1="{y + k * t}" x2="{x + C}" y2="{y + k * t}" stroke="{FAINT}" stroke-width="3"/>')
            o.append(f'<line x1="{x}" y1="{y + C / 2}" x2="{x + C}" y2="{y + C / 2}" stroke="{FAINT}" stroke-width="3" stroke-dasharray="4 12"/>')
            o.append(f'<line x1="{x + C / 2}" y1="{y}" x2="{x + C / 2}" y2="{y + C}" stroke="{FAINT}" stroke-width="3" stroke-dasharray="4 12"/>')
            o.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" fill="none" stroke="{GUIDE}" stroke-width="4"/>')
            o.append(f'<line x1="{x}" y1="{y + C + C / 6}" x2="{x + C}" y2="{y + C + C / 6}" stroke="{FAINT}" stroke-width="3" stroke-dasharray="14 10"/>')
            o.append(f'<text x="{x}" y="{y - 18}" font-family="Helvetica, Arial, sans-serif" font-size="30" fill="{LABEL}">{n}</text>')
    o.append(f'<text x="{X0}" y="{H - 70}" font-family="Helvetica, Arial, sans-serif" font-size="34" fill="{LABEL}">'
             'Then: python scripts/import_sheet.py your-sheet.png --master Bold --chars "A B C ..."  '
             '(cells 1 to 30, left to right, top to bottom; dashed line below each cell = descender)</text>')
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "confu-grid-A4.svg")
    open(p, "w").write(svg())
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), p, "-o", p[:-4] + ".png"], check=True)
        subprocess.run(["rsvg-convert", "-f", "pdf", p, "-o", p[:-4] + ".pdf"], check=True)
    print("wrote", os.listdir(OUT))
