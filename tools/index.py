"""Writes index.json and thumbs/ from sets/: what cars read to show the gallery.

Cars download index.json from this repository's main branch, show the thumbnails, and fetch a
set's full files only when a driver chooses it. Every file is listed with its size and SHA-256,
and a car refuses anything that does not match. Run by .github/workflows/index.yml on every push
to main; it can be run by hand too:  python tools/index.py
"""
import hashlib, json, os
from PIL import Image
ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
SETS, THUMBS = os.path.join(ROOT, "sets"), os.path.join(ROOT, "thumbs")
THUMB = {"main": (640, 360), "strip": (1008, 71)}
os.makedirs(THUMBS, exist_ok=True)
keep, out = set(), []
for name in sorted(os.listdir(SETS)):
    d = os.path.join(SETS, name)
    try: pack = json.load(open(os.path.join(d, "pack.json"), encoding="utf-8"))
    except Exception: continue
    files = []
    for f in sorted(os.listdir(d)):
        base, ext = os.path.splitext(f); ext = ext[1:].lower()
        if not base.startswith(name + "_") or ext not in ("webp", "jpg", "jpeg", "png", "mp4"): continue
        screen = base[len(name) + 1:]
        if screen not in THUMB: continue
        p = os.path.join(d, f); data = open(p, "rb").read()
        item = {"screen": screen, "type": "video" if ext == "mp4" else "picture",
                "path": f"sets/{name}/{f}", "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        if ext != "mp4":
            t = f"{name}_{screen}.webp"; keep.add(t)
            im = Image.open(p).convert("RGB").resize(THUMB[screen], Image.LANCZOS)
            im.save(os.path.join(THUMBS, t), "WEBP", quality=80, method=6)
            item["thumb"] = f"thumbs/{t}"
        files.append(item)
    if not any(x["type"] == "picture" for x in files): continue
    out.append({"name": name, "title": pack.get("title", name), "author": pack.get("author", ""),
                "collection": "official" if pack.get("collection") == "official" else "community",
                "files": files})
for f in os.listdir(THUMBS):
    if f not in keep: os.remove(os.path.join(THUMBS, f))
json.dump({"version": 1, "sets": out}, open(os.path.join(ROOT, "index.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print(f"index.json: {len(out)} sets")
