"""Fits any picture to a screen: scales it to cover the screen, crops the middle, and saves WebP
under the size limit. Used by the submission form, so people can send any size.

    python tools/fit.py <picture> <main|strip> <out.webp> [--focus 0.0-1.0]

--focus moves the crop along the long side (0 = left/top, 0.5 = middle, 1 = right/bottom).
"""
import io, os, sys
from PIL import Image, ImageOps

SIZE = {"main": (2560, 1440), "strip": (4032, 284)}
MAX_BYTES = {"main": 3_000_000, "strip": 1_500_000}
MAX_SOURCE_PIXELS = 200_000_000   # refuse absurd files instead of running out of memory

def fit(src, screen, out, focus=0.5):
    Image.MAX_IMAGE_PIXELS = MAX_SOURCE_PIXELS
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA"); bg = Image.new("RGBA", im.size, (0, 0, 0, 255)); im = Image.alpha_composite(bg, im)
        im = im.convert("RGB")
        w, h = SIZE[screen]
        pic = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(focus, 0.5) if im.width / im.height > w / h else (0.5, focus))
    for q in (90, 86, 82, 78, 74, 70, 65, 60, 55, 50):
        buf = io.BytesIO(); pic.save(buf, "WEBP", quality=q, method=6)
        if buf.tell() <= MAX_BYTES[screen]: break
    open(out, "wb").write(buf.getvalue())
    return q, buf.tell()

if __name__ == "__main__":
    a = sys.argv[1:]; focus = 0.5
    if "--focus" in a: i = a.index("--focus"); focus = float(a[i + 1]); del a[i:i + 2]
    q, n = fit(a[0], a[1], a[2], focus)
    print(f"{a[2]}: {SIZE[a[1]][0]}x{SIZE[a[1]][1]}, WebP quality {q}, {n / 1e6:.2f} MB")
