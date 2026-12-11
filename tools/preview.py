import sys
"""Draws each set with the screen items over it (templates), for the reviewer and the author."""
import os, sys
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), ".."); OUT = os.path.join(ROOT, "previews"); os.makedirs(OUT, exist_ok=True)
SETS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "sets")
for name in sorted(os.listdir(SETS)):
    d = os.path.join(SETS, name)
    for screen in ("main", "strip"):
        src = next((os.path.join(d, f) for f in os.listdir(d) if f.startswith(f"{name}_{screen}.") and not f.endswith(".mp4")), None)
        if not src: continue
        pic = Image.open(src).convert("RGBA")
        over = Image.open(os.path.join(ROOT, "templates", f"overlay_{screen}.png")).convert("RGBA").resize(pic.size)
        Image.alpha_composite(pic, over).convert("RGB").save(os.path.join(OUT, f"{name}_{screen}.jpg"), quality=85)
        print("preview", name, screen)
