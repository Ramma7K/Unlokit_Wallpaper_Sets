"""Copies the approved sets into the car app, ready for the next build.

    python tools/ship.py <app>/src/main/assets/backgrounds

Writes each picture as <set>_main.webp / <set>_strip.webp and collections.json, which tells the car
each set's title, who made it and whether it is Official or Community. Videos are not shipped.
"""
import json, os, shutil, sys
ROOT = os.path.join(os.path.dirname(__file__), "..", "sets"); OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):            # what was shipped before goes; README.txt stays
    if f.endswith(".webp") or f == "collections.json": os.remove(os.path.join(OUT, f))
meta = {}
for name in sorted(os.listdir(ROOT)):
    d = os.path.join(ROOT, name)
    if not os.path.isfile(os.path.join(d, "pack.json")): continue
    pack = json.load(open(os.path.join(d, "pack.json"), encoding="utf-8"))
    files = [f for f in os.listdir(d) if f.startswith(name + "_") and f.endswith(".webp")]
    if not files: continue
    for f in files: shutil.copy2(os.path.join(d, f), os.path.join(OUT, f))
    meta[name] = {"title": pack["title"], "author": pack["author"], "collection": pack.get("collection", "community")}
json.dump(meta, open(os.path.join(OUT, "collections.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"shipped {len(meta)} sets to {OUT}")
