#!/usr/bin/env python3
"""Validate the built fonts: OpenType Sanitizer (what browsers run), naming and style linking."""
import glob, os, subprocess, sys
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECT = {"Regular": (400, 0b1000000), "Italic": (400, 0b1), "Bold": (700, 0b100000), "Bold Italic": (700, 0b100001)}
ok = True
for path in sorted(glob.glob(os.path.join(ROOT, "fonts", "*", "Confu-*.*"))):
    if not path.endswith((".otf", ".woff2")):
        continue
    r = subprocess.run([sys.executable, "-m", "ots", path, os.devnull], capture_output=True, text=True)
    f = TTFont(path)
    style = f["name"].getDebugName(2)
    wt, bits = EXPECT[style]
    linked = f["OS/2"].usWeightClass == wt and (f["OS/2"].fsSelection & 0b1100001) == bits
    good = r.returncode == 0 and linked and f["name"].getDebugName(1) == "Confu"
    ok &= good
    print(("OK  " if good else "FAIL"), os.path.relpath(path, ROOT), "|", style, "|", "ots ok" if r.returncode == 0 else r.stderr.strip())
sys.exit(0 if ok else 1)
