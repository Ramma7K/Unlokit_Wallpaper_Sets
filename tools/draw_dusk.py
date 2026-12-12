"""Draws the official Dusk set at each screen's exact size, so nothing is ever enlarged.

    python tools/draw_dusk.py

Both screens show one scene: a dusk sky over layered ridges. Every pixel is computed at 2x the
screen size and averaged down, so ridge edges are smooth; a fine noise is added before rounding
so the long sky gradients do not band. The instrument picture keeps its left part (behind the
car's gauges) dark.
"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "sets", "unlokit_dusk")
SS = 2  # supersampling


def ridge(x, seed, octaves=7, rough=0.48):
    """A smooth 1-D mountain line at world position x (any units), values about -1..1."""
    rng = np.random.default_rng(seed)
    y = np.zeros_like(x)
    amp, freq = 1.0, 1.0
    for _ in range(octaves):
        phase = rng.uniform(0, 1000)
        n = 4
        k = rng.uniform(0.6, 1.4, n); ph = rng.uniform(0, 2 * np.pi, n)
        layer = sum(np.sin((x + phase) * freq * k[i] + ph[i]) for i in range(n)) / n
        # Sharpen crests a little, like real ridges.
        if 1.5 < freq < 9: layer = 0.6 - np.abs(layer) * 1.2
        y += amp * layer
        amp *= rough; freq *= 2.03
    return y / 1.6


def lerp(a, b, t):
    return a + (b - a) * t[..., None]


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def scene(w, h, view_x0, view_x1, horizon, sun_x, sun_y, ridge_scale, strip=False):
    """Renders [view_x0, view_x1] of the world into w x h. horizon/sun_y are fractions of height."""
    W, H = w * SS, h * SS
    xs = np.linspace(view_x0, view_x1, W)
    ys = np.linspace(0, 1, H)[:, None]
    # Sky: deep indigo at top, violet, rose, ember at the horizon.
    stops = [(0.00, (8, 6, 22)), (0.35, (34, 16, 52)), (0.62, (92, 30, 78)),
             (0.82, (176, 70, 72)), (0.93, (232, 128, 70)), (1.00, (250, 182, 110))]
    t = np.clip(ys / horizon, 0, 1).repeat(W, axis=1)
    sky = np.zeros((H, W, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (t >= p0) & (t <= p1)
        u = smooth((t - p0) / (p1 - p0))
        seg = lerp(np.array(c0, float), np.array(c1, float), u)
        sky[m] = seg[m]
    # Sun glow: a wide soft halo and a bright core sitting on the horizon.
    aspect = W / H
    gx = (np.linspace(0, 1, W)[None, :] - sun_x) * (aspect if not strip else aspect * 0.18)
    gy = ys - sun_y
    d = np.sqrt(gx ** 2 + gy ** 2)
    halo = np.exp(-(d / 0.55) ** 2) * 0.55 + np.exp(-(d / 0.18) ** 2) * 0.6
    sky += halo[..., None] * np.array([255, 150, 90]) * 0.55
    core = smooth((0.045 - d) / 0.012)
    sky = lerp(sky, np.array([255, 232, 190.0]), core * 0.95)
    # A few faint stars high up, fixed in world space so both screens agree.
    rng = np.random.default_rng(7)
    star_world = rng.uniform(-50, 50, 2600); star_y = rng.uniform(0, 0.42, 2600) ** 1.3
    star_b = rng.uniform(0.15, 0.7, 2600)
    for sx, sy, sb in zip(star_world, star_y, star_b):
        if not (view_x0 <= sx <= view_x1): continue
        px = int((sx - view_x0) / (view_x1 - view_x0) * (W - 1)); py = int(sy * horizon * (H - 1))
        fade = 1 - smooth(np.array(sy / 0.42))
        r = max(1, SS)
        sky[max(py - r, 0):py + r, max(px - r, 0):px + r] += 255 * sb * float(fade) * 0.6
    img = sky
    # Ridges from far to near: lower, darker and sharper as they come closer; the far ones take
    # the sky's colour (haze).
    layers = [  # seed, height above horizon, amplitude, colour, haze
        (11, -0.10, 0.10, (78, 34, 80), 0.55),
        (23, -0.03, 0.13, (52, 24, 62), 0.38),
        (37, 0.05, 0.15, (32, 15, 44), 0.22),
        (41, 0.14, 0.15, (18, 9, 28), 0.10),
        (53, 0.24, 0.14, (9, 5, 16), 0.0),
    ]
    yy = np.linspace(0, 1, H)[:, None]
    for i, (seed, base, amp, col, haze) in enumerate(layers):
        vs = 1.25 if strip else 1.0   # the strip is short: same mountains, taller share of it
        line = horizon + base * vs - amp * vs * ridge(xs * ridge_scale * (1 + i * 0.35), seed)
        edge = (yy - line[None, :]) * H  # pixels below the ridge line
        cover = np.clip(edge + 0.5, 0, 1)
        # Light from the sun on the ridge tops.
        rim = np.exp(-np.clip(edge, 0, None) / (1.5 * SS)) * cover * (1 if i < 2 else 0)
        sunside = np.exp(-((np.linspace(0, 1, W)[None, :] - sun_x) / 0.35) ** 2)
        c = np.array(col, float)
        fill = lerp(c, np.array([232, 128, 70.0]), np.full(cover.shape, haze * 0.25))
        fill = fill + (rim * sunside * (0.5 - i * 0.07))[..., None] * np.array([220, 110, 70])
        # Haze thickens towards the bottom of each layer only a little.
        img = lerp(img, fill, cover)
    # Gentle mist in the valleys between layers.
    mist = np.exp(-((yy - (horizon + 0.12)) / 0.08) ** 2) * 0.10
    img = img + mist[..., None] * np.array([150, 70, 110])
    return img


def finish(img, w, h, path, dark_left=None):
    if dark_left:
        x = np.linspace(0, 1, img.shape[1])[None, :, None]
        k = 0.55 + 0.45 * smooth((x - dark_left[0]) / (dark_left[1] - dark_left[0]))
        img = img * k
    small = img.reshape(h, SS, w, SS, 3).mean(axis=(1, 3))
    small += np.random.default_rng(1).uniform(-0.5, 0.5, small.shape)  # dither
    Image.fromarray(np.clip(small + 0.5, 0, 255).astype(np.uint8)).save(path, "WEBP", quality=95, method=6)
    print(path, os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    # Main screen 2560 x 1440: a 16:9 window on the world, sun a little right of centre.
    m = scene(2560, 1440, -4.0, 4.0, horizon=0.60, sun_x=0.56, sun_y=0.52, ridge_scale=0.9)
    finish(m, 2560, 1440, os.path.join(OUT, "unlokit_dusk_main.webp"))
    # Instrument screen 4032 x 284: a wide panorama of the same world, sun on the right, gauges
    # area (left 1220 px of 4032) kept dark.
    s = scene(4032, 284, -6.3, 6.3, horizon=0.58, sun_x=0.70, sun_y=0.52, ridge_scale=0.9, strip=True)
    finish(s, 4032, 284, os.path.join(OUT, "unlokit_dusk_strip.webp"), dark_left=(0.22, 0.42))
