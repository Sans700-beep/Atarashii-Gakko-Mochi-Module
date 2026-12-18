"""Builds the 'Blue Sphere Stage' visualizer images (viz_*.png).

Run from the theme repo root:  python3 make_viz.py [out_dir]   (default out_dir: theme/images)
Reads assets/personaje_1..4.png (black and white line-art portraits).

viz_girl1..4.png  glossy blue glass sphere with a member inside (album style), 192px = 64dp at 3x
viz_glow.png      soft blue halo that sits behind each sphere, 132px (a blur, low res is enough)
viz_shock.png     manga impact ring: white ring + speed ticks, red accent ticks, 240px = 80dp at 3x
viz_bubble.png    tiny glass bubble that rises between the spheres, 36px = 12dp at 3x
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else "theme/images"
os.makedirs(OUT, exist_ok=True)

NAVY = np.array([11, 23, 55], float)
PAPER = np.array([244, 248, 255], float)     # the line art's white, a hair of blue so it sits in the glass
RED = (215, 38, 61, 255)
K = 4                                        # supersampling


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grid(n):
    y, x = np.mgrid[0:n, 0:n].astype(float)
    return x / n, y / n                     # 0..1


def rgba(rgb, a):
    out = np.zeros(rgb.shape[:2] + (4,), np.uint8)
    out[..., :3] = np.clip(rgb, 0, 255)
    out[..., 3] = np.clip(a * 255, 0, 255)
    return Image.fromarray(out, "RGBA")


def over(base, rgb, a):
    """alpha-composite a colour layer (rgb HxWx3 or 3, alpha HxW) over base (float HxWx4, straight alpha)"""
    a = a[..., None]
    out_a = a + base[..., 3:] * (1 - a)
    rgb = np.broadcast_to(np.asarray(rgb, float), base[..., :3].shape)
    out_rgb = (rgb * a + base[..., :3] * base[..., 3:] * (1 - a)) / np.maximum(out_a, 1e-6)
    base[..., :3] = out_rgb
    base[..., 3:] = out_a
    return base


def sphere(i, px=192):
    n = px * K
    x, y = grid(n)
    cx, cy, R = 0.5, 0.5, 0.47
    r = np.hypot(x - cx, y - cy) / R                       # 0 centre .. 1 edge
    inside = 1 - smooth(0.985, 1.0, r)                    # anti-aliased disc
    img = np.zeros((n, n, 4), float)

    # 1. glass body: cobalt, lit from the upper left, darker to the rim
    lx = np.hypot(x - 0.40, y - 0.34) / (R * 1.35)
    body = np.array([92, 150, 255]) * (1 - smooth(0, 1, lx))[..., None] + np.array([8, 34, 150]) * smooth(0, 1, lx)[..., None]
    img = over(img, body, inside)

    # 2. the member inside, recoloured navy on pale blue, in a circle a little smaller than the ball
    src = Image.open(f"assets/personaje_{i}.png").convert("RGBA")
    w, h = src.size
    side = min(w, h)
    src = src.crop(((w - side) // 2, 0, (w - side) // 2 + side, side))
    pr = 0.80                                              # portrait radius, in sphere radii
    psize = int(2 * pr * R * n)
    src = np.asarray(src.resize((psize, psize), Image.LANCZOS), float) / 255
    lum = (src[..., 0] * 0.3 + src[..., 1] * 0.59 + src[..., 2] * 0.11)
    port_rgb = NAVY + (PAPER - NAVY) * smooth(0.25, 0.75, lum)[..., None]
    port_a = src[..., 3]
    off = (n - psize) // 2
    canvas_rgb = np.zeros((n, n, 3))
    canvas_a = np.zeros((n, n))
    canvas_rgb[off:off + psize, off:off + psize] = port_rgb
    canvas_a[off:off + psize, off:off + psize] = port_a
    canvas_a *= 1 - smooth(pr - 0.03, pr, r)              # round, soft-edged window
    img = over(img, canvas_rgb, canvas_a)

    # 3. fresnel: the glass turns blue toward its edge, over the portrait too
    fres = smooth(0.62, 1.0, r) * 0.92 * inside
    img = over(img, np.array([28, 82, 235]), fres)
    deep = smooth(0.86, 1.0, r) * 0.55 * inside
    img = over(img, np.array([6, 22, 110]), deep)

    # 4. bottom caustic: light bouncing inside the glass, a soft cyan crescent low right
    cau = smooth(0.70, 0.93, r) * (1 - smooth(0.93, 0.99, r)) * smooth(0.05, 0.35, (y - cy) / R + 0.15 * (x - cx) / R)
    img = over(img, np.array([140, 205, 255]), cau * 0.75 * inside)

    # 5. glass edge: a thin bright rim line
    rim = smooth(0.94, 0.975, r) * (1 - smooth(0.975, 1.0, r))
    img = over(img, np.array([200, 225, 255]), rim * 0.9)

    # 6. specular: a crisp crescent of window light along the upper-left rim
    rr = 0.88
    a_in = 1 - smooth(rr - 0.015, rr, r)                                   # inside the inner circle
    r_off = np.hypot(x - cx - 0.055, y - cy - 0.075) / R                   # same circle, nudged down-right
    a_out = smooth(rr - 0.015, rr, r_off)                                  # but outside the nudged one
    toward = np.clip(((cx - x) * 0.6 + (cy - y) * 0.8) / R, 0, 1)         # strongest facing the light
    spec = a_in * a_out * smooth(0.15, 0.75, toward) * 0.92
    img = over(img, np.array([255, 255, 255]), spec)

    out = rgba(img[..., :3], img[..., 3]).resize((px, px), Image.LANCZOS)
    out.save(f"{OUT}/viz_girl{i}.png", optimize=True)


def glow(px=132):
    n = px * 2
    x, y = grid(n)
    r = np.hypot(x - 0.5, y - 0.5) / 0.5
    a = (1 - smooth(0.0, 1.0, r)) ** 1.6 * 0.95
    col = np.array([70, 140, 255]) * np.ones((n, n, 1))
    col = col + (np.array([210, 232, 255]) - col) * (1 - smooth(0.0, 0.45, r))[..., None]
    rgba(col, a).resize((px, px), Image.LANCZOS).save(f"{OUT}/viz_glow.png", optimize=True)


def shock(px=240):
    n = px * K
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = n / 2
    # main ring
    r = n * 0.335
    d.ellipse((c - r, c - r, c + r, c + r), outline=(255, 255, 255, 255), width=int(n * 0.020))
    # inner thin echo
    r2 = n * 0.30
    d.ellipse((c - r2, c - r2, c + r2, c + r2), outline=(170, 205, 255, 200), width=int(n * 0.007))
    # manga speed ticks: 12 long white wedges, the 4 diagonals in armband red
    for k in range(12):
        a = k * math.tau / 12 + math.tau / 24
        diag = k % 3 == 1
        r0, r1 = n * 0.375, n * (0.47 if k % 2 else 0.435)
        w = n * (0.016 if diag else 0.013)
        px_ = math.cos(a + math.pi / 2) * w
        py_ = math.sin(a + math.pi / 2) * w
        poly = [(c + math.cos(a) * r0 + px_, c + math.sin(a) * r0 + py_),
                (c + math.cos(a) * r0 - px_, c + math.sin(a) * r0 - py_),
                (c + math.cos(a) * r1, c + math.sin(a) * r1)]
        d.polygon(poly, fill=RED if diag else (255, 255, 255, 255))
    im.resize((px, px), Image.LANCZOS).save(f"{OUT}/viz_shock.png", optimize=True)


def bubble(px=36):
    n = px * 8
    x, y = grid(n)
    r = np.hypot(x - 0.5, y - 0.5) / 0.46
    inside = 1 - smooth(0.96, 1.0, r)
    img = np.zeros((n, n, 4), float)
    img = over(img, np.array([90, 160, 255]), inside * (0.18 + 0.5 * smooth(0.55, 1.0, r)))
    img = over(img, np.array([215, 235, 255]), smooth(0.80, 0.93, r) * (1 - smooth(0.93, 1.0, r)) * 0.95)
    hi = 1 - smooth(0.05, 0.14, np.hypot(x - 0.36, y - 0.33))
    img = over(img, np.array([255, 255, 255]), hi)
    rgba(img[..., :3], img[..., 3]).resize((px, px), Image.LANCZOS).save(f"{OUT}/viz_bubble.png", optimize=True)


if __name__ == "__main__":
    for i in range(1, 5):
        sphere(i)
        print("viz_girl%d" % i)
    glow()
    shock()
    bubble()
    print("viz_glow, viz_shock, viz_bubble ->", OUT)
