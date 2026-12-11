"""Checks every set folder against CONTRIBUTING.md. Exit 1 on any failure; writes a summary for the PR."""
import hashlib, json, os, re, subprocess, sys
from PIL import Image, ImageStat

BASE = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
# The sets to check: this copy's own, or (in the trusted reply job) a submission's, given as a path.
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(BASE, "sets")
if len(sys.argv) > 1: BASE = os.path.dirname(os.path.dirname(ROOT))
SIZE = {"main": (2560, 1440), "strip": (4032, 284)}
MAX_MB = {"main": 3, "strip": 1.5}
VIDEO = {"main": [(2560, 1440), (1920, 1080)], "strip": [(4032, 284), (4032, 288)]}
VIDEO_MB = {"main": 30, "strip": 15}
VIDEO_KBPS = {"main": 8500, "strip": 4300}
NAME = re.compile(r"^[a-z0-9_]+$")
errors, notes, seen = [], [], {}

def err(m): errors.append(m.replace(BASE + os.sep, "").replace(os.sep, "/"))

def check_picture(path, screen):
    mb = os.path.getsize(path) / 1e6
    if mb > MAX_MB[screen]: err(f"{path}: {mb:.1f} MB, limit {MAX_MB[screen]} MB")
    with Image.open(path) as im:
        if im.size != SIZE[screen]: err(f"{path}: {im.size[0]}×{im.size[1]}, must be {SIZE[screen][0]}×{SIZE[screen][1]}")
        if "transparency" in im.info or (im.mode in ("RGBA", "LA") and im.getextrema()[-1][0] < 255):
            err(f"{path}: has transparency")
        if screen == "strip":
            g = im.convert("L")
            gauge = g.crop((0, 0, 1220, 284))
            mean = ImageStat.Stat(gauge).mean[0] / 255
            if mean > 0.35: err(f"{path}: the gauge area (left 1220 px) is too bright ({mean:.0%} average, limit 35%)")
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h in seen: err(f"{path}: same file as {seen[h]}")
    seen[h] = path

def check_video(path, screen):
    mb = os.path.getsize(path) / 1e6
    if mb > VIDEO_MB[screen]: err(f"{path}: {mb:.1f} MB, limit {VIDEO_MB[screen]} MB")
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                                  capture_output=True, text=True).stdout or "{}")
    streams = p.get("streams", [])
    v = [s for s in streams if s.get("codec_type") == "video"]
    if any(s.get("codec_type") == "audio" for s in streams): err(f"{path}: remove the sound track")
    if len(v) != 1: return err(f"{path}: needs exactly one video stream")
    v = v[0]
    if v.get("codec_name") != "h264": err(f"{path}: codec {v.get('codec_name')}, must be H.264")
    if v.get("profile") not in ("High", "Main", "Constrained Baseline", "Baseline"): err(f"{path}: profile {v.get('profile')}")
    if int(v.get("level", 0)) > 51: err(f"{path}: level {v.get('level')}, must be 5.1 or lower")
    if (int(v["width"]), int(v["height"])) not in VIDEO[screen]: err(f"{path}: {v['width']}×{v['height']} not allowed")
    if v.get("pix_fmt") != "yuv420p": err(f"{path}: pixel format {v.get('pix_fmt')}, must be yuv420p")
    num, den = map(int, v.get("avg_frame_rate", "0/1").split("/"))
    if den == 0 or not 24.5 <= num / den <= 30.5: err(f"{path}: {v.get('avg_frame_rate')} fps, must be 25 or 30")
    dur = float(p.get("format", {}).get("duration", 0))
    if not 5 <= dur <= 30.5: err(f"{path}: {dur:.1f} s long, must be 5 to 30 s")
    kbps = int(p.get("format", {}).get("bit_rate", 0)) / 1000
    if kbps > VIDEO_KBPS[screen]: err(f"{path}: {kbps:.0f} kbit/s, limit {VIDEO_KBPS[screen] - 500}")

for name in sorted(os.listdir(ROOT)) if os.path.isdir(ROOT) else []:
    d = os.path.join(ROOT, name)
    if not os.path.isdir(d): continue
    if not NAME.match(name): err(f"sets/{name}: folder name must be lower case letters, digits and _")
    try:
        pack = json.load(open(os.path.join(d, "pack.json"), encoding="utf-8"))
        for k in ("title", "author", "licence"):
            if not str(pack.get(k, "")).strip(): err(f"sets/{name}/pack.json: '{k}' is missing")
        if pack.get("licence") != "CC-BY-4.0": err(f"sets/{name}/pack.json: licence must be CC-BY-4.0")
    except Exception as e:
        err(f"sets/{name}/pack.json: {e}")
    stills = set()
    for f in sorted(os.listdir(d)):
        if f == "pack.json": continue
        m = re.match(rf"^{re.escape(name)}_(main|strip)\.(webp|jpg|jpeg|png|mp4)$", f)
        if not m: err(f"sets/{name}/{f}: name must be {name}_main or {name}_strip with .webp, .jpg, .png or .mp4"); continue
        path = os.path.join(d, f)
        if m.group(2) == "mp4": check_video(path, m.group(1))
        else: check_picture(path, m.group(1)); stills.add(m.group(1))
    for f in os.listdir(d):
        m = re.match(rf"^{re.escape(name)}_(main|strip)\.mp4$", f)
        if m and m.group(1) not in stills: err(f"sets/{name}: {f} needs a still picture for the same screen")
    if not stills: err(f"sets/{name}: no picture found")

out = ["## Checks", ""] + ([f"- ❌ {e}" for e in errors] or ["- ✅ Everything passes."])
open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a", encoding="utf-8").write("\n".join(out) + "\n")
open("check-report.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
sys.exit(1 if errors else 0)
