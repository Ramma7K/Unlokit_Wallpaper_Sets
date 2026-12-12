"""Reads a submission issue (form) from $BODY and writes sets/<name>/ with its files and pack.json."""
import json, os, re, sys, urllib.request
body, login = os.environ["BODY"], os.environ["LOGIN"]
# Sets sent by the repository owner are Unlokit's own: they land in the Official collection.
official = login.lower() == os.environ.get("OWNER", "").lower()
fields = dict(re.findall(r"### (.+?)\n\n(.*?)(?=\n### |\Z)", body, re.S))
def field(prefix):
    for k, v in fields.items():
        if k.startswith(prefix): return v.strip()
    return ""
name = field("Set name").lower().strip()
if not re.fullmatch(r"[a-z0-9_]+", name): sys.exit(f"Set name '{name}' must use lower case letters, digits and _")
credit = field("Name to show")
if not credit or credit == "_No response_": credit = "Unlokit" if official else login
d = os.path.join("sets", name); os.makedirs(d, exist_ok=True)
def urls(text): return re.findall(r"https://github\.com/user-attachments/(?:assets|files)/[^\s\)\"'>]+", text)
def fetch(url, screen):
    with urllib.request.urlopen(url) as r:
        data = r.read(); ctype = r.headers.get("Content-Type", "")
    ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "video/mp4": "mp4"}.get(ctype.split(";")[0])
    if not ext: sys.exit(f"Unsupported file type {ctype} for the {screen} screen")
    if ext == "mp4": open(os.path.join(d, f"{name}_{screen}.{ext}"), "wb").write(data); return
    # Any picture size is accepted: it is fitted to the screen and saved as WebP under the limit.
    tmp = os.path.join(d, f"upload_{screen}.{ext}"); open(tmp, "wb").write(data)
    try:
        sys.path.insert(0, os.path.dirname(__file__)); from fit import fit
        fit(tmp, screen, os.path.join(d, f"{name}_{screen}.webp"))
    except Exception as e:
        sys.exit(f"The {screen} screen picture could not be read: {e}")
    finally:
        os.remove(tmp)
for screen, label in (("main", "Main screen picture"), ("strip", "Instrument screen picture")):
    for u in urls(field(label))[:1]: fetch(u, screen)
for u in urls(field("Video"))[:2]:
    # a video's screen is decided by its shape once downloaded
    tmp = os.path.join(d, "video.tmp"); urllib.request.urlretrieve(u, tmp)
    import subprocess
    w = int(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width","-of","csv=p=0",tmp],capture_output=True,text=True).stdout.strip() or 0)
    os.replace(tmp, os.path.join(d, f"{name}_{'strip' if w >= 4000 else 'main'}.mp4"))
title = name.replace("_", " ").title()
json.dump({"title": title, "author": credit, "licence": "CC-BY-4.0", "collection": "official" if official else "community", "submitted_by": login}, open(os.path.join(d, "pack.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
open("set-name.txt", "w").write(name)
print("wrote", d)
