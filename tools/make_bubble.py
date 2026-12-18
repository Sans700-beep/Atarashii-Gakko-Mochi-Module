#!/usr/bin/env python3
"""Atarashii Gakko - manga speech-bubble lyrics card.

Renders, with the SAME distance-field maths as shaders/bubble.agsl:
  bubble_body.png  328x104 dp @3x  body only (no tail) - fallback under the shader
  bubble_tab.png    72x20 dp @3x   red "LYRICS" caption tab on the top-left edge
  preview.png                      mock-up: tail on each girl, "everyone", and the no-lyrics thought bubble

Usage (from the theme repo root):
  python3 make_bubble.py --out theme/images --preview preview.png
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 3                      # px per dp
W, H = 328, 104            # shader block / body image, dp
CX, BX, BY, HX, HY, RAD = 164.0, 162.0, 41.0, 154.0, 38.0, 22.0
BASEY, TIPY, STROKE, SX, SY = 70.0, 99.0, 2.6, 3.5, 4.0
GIRLS = [-126.0, -42.0, 42.0, 126.0]
BLOCK_Y = 10               # the shader / body image sit 10 dp below the stack's top

NAVY = np.array([0x0B, 0x17, 0x37]) / 255.0
RED = np.array([0xD7, 0x26, 0x3D]) / 255.0
TONE = np.array([0.851, 0.878, 0.937])

FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_XBOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FONT_SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, px):
    try:
        return ImageFont.truetype(path, px)
    except OSError:
        return ImageFont.load_default()


# ---------- distance fields (numpy ports of bubble.agsl) ----------
def sd_round_box(px, py, bx, by, r):
    qx, qy = np.abs(px) - bx + r, np.abs(py) - by + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_tri(px, py, p0, p1, p2):
    def edge(a, b):
        ex, ey = b[0] - a[0], b[1] - a[1]
        vx, vy = px - a[0], py - a[1]
        t = np.clip((vx * ex + vy * ey) / (ex * ex + ey * ey), 0, 1)
        qx, qy = vx - ex * t, vy - ey * t
        return qx * qx + qy * qy, (ex, ey), (vx, vy)
    d0, e0, v0 = edge(p0, p1)
    d1, e1, v1 = edge(p1, p2)
    d2, e2, v2 = edge(p2, p0)
    s = np.sign(e0[0] * e2[1] - e0[1] * e2[0])
    c0 = s * (v0[0] * e0[1] - v0[1] * e0[0])
    c1 = s * (v1[0] * e1[1] - v1[1] * e1[0])
    c2 = s * (v2[0] * e2[1] - v2[1] * e2[0])
    dd = np.minimum(np.minimum(d0, d1), d2)
    cc = np.minimum(np.minimum(c0, c1), c2)
    return -np.sqrt(dd) * np.sign(cc)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def tail(px, py, s, length, hw, tip_y):
    xg = GIRLS[s]
    base = np.array([CX + xg * 0.8, BASEY])
    tip = base + (np.array([CX + xg, tip_y]) - base) * length
    return sd_tri(px, py, (base[0] - hw, BASEY), (base[0] + hw, BASEY), tuple(tip))


def shape(px, py, mode, s=1, length=1.0):
    d = sd_round_box(px - BX, py - BY, HX, HY, RAD)
    if mode == "solo":
        d = smin(d, tail(px, py, s, length, 17.0, TIPY), 3.0)
    elif mode == "all":
        for i in range(4):
            d = smin(d, tail(px, py, i, length, 11.0, TIPY - 4.0), 2.5)
    elif mode == "thought":
        xg = GIRLS[s]
        bx, tx = CX + xg * 0.8, CX + xg
        for t, cy, r in ((0.12, 86.9, 5.6), (0.52, 93.0, 4.2), (0.90, 97.6, 3.0)):
            d = np.minimum(d, np.hypot(px - (bx + (tx - bx) * t), py - cy) - r * length)
    return d


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def render(mode, s=1, length=1.0, scale=S):
    """RGBA uint8 image of the bubble, W x H dp at `scale` px/dp (premultiplied composite -> straight alpha)."""
    ys, xs = np.mgrid[0:H * scale, 0:W * scale].astype(np.float64)
    px, py = (xs + 0.5) / scale, (ys + 0.5) / scale
    aa = 0.75 / scale
    d = shape(px, py, mode, s, length)
    ds = shape(px - SX, py - SY, mode, s, length)

    gx = (px + py) * 0.7071 / 5.0
    gy = (px - py) * 0.7071 / 5.0
    dot_dist = np.hypot(gx - np.floor(gx) - 0.5, gy - np.floor(gy) - 0.5) * 5.0
    fade = np.clip(1 - np.hypot((px - 316) / 92, (py - 3) / 50), 0, 1)
    rr = 1.7 * fade
    dot_a = (1 - smoothstep(rr - aa, rr + aa, dot_dist)) * (rr >= 0.15)
    paper = 1.0 + (TONE - 1.0) * dot_a[..., None]

    shadow_a = 1 - smoothstep(-aa, aa, ds)
    fill_a = 1 - smoothstep(-aa, aa, d)
    inner = 1 - smoothstep(-STROKE - aa, -STROKE + aa, d)
    ink = NAVY + (paper - NAVY) * inner[..., None]

    rgb = RED * shadow_a[..., None]
    a = shadow_a
    rgb = ink * fill_a[..., None] + rgb * (1 - fill_a[..., None])
    a = fill_a + a * (1 - fill_a)
    out = np.zeros(a.shape + (4,))
    nz = a > 1e-6
    out[..., :3][nz] = rgb[nz] / a[nz][..., None]
    out[..., 3] = a
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def make_tab(scale=S):
    w, h = 72 * scale, 20 * scale
    img = Image.new("RGBA", (w + 4 * scale, h + 4 * scale), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    r = 6 * scale
    # navy offset shadow, red body, navy outline
    dr.rounded_rectangle((2 * scale, 2 * scale, w + 2 * scale - 1, h + 2 * scale - 1), r, fill=(0x0B, 0x17, 0x37, 255))
    dr.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=(0xD7, 0x26, 0x3D, 255), outline=(0x0B, 0x17, 0x37, 255), width=int(2 * scale))
    note = font(FONT_SYM, int(11 * scale))
    txt = font(FONT_XBOLD, int(10 * scale))
    label = "LYRICS"
    tw = dr.textlength(label, font=txt)
    nw = dr.textlength("\u266a", font=note)
    gap = 3 * scale
    x0 = (w - (nw + gap + tw)) / 2
    dr.text((x0, h / 2), "\u266a", font=note, fill="white", anchor="lm")
    dr.text((x0 + nw + gap, h / 2 + scale * 0.5), label, font=txt, fill="white", anchor="lm")
    # final asset: 76 x 24 dp including the 2 dp shadow
    return img


# ---------- preview ----------
def portrait(path, size):
    try:
        im = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
        return im
    except OSError:
        return None


def draw_lyrics(img, ox, oy, lines, sung_chars, scale=S):
    """two lyric lines centred on the body (stack y = 51 dp), sung part navy, upcoming grey"""
    dr = ImageDraw.Draw(img)
    f = font(FONT_BOLD, int(12 * scale * 1.06))
    f2 = font(FONT_BOLD, int(12 * scale * 0.94))
    cx = ox + CX * scale
    y1, y2 = oy + 43 * scale, oy + 62 * scale
    l1 = lines[0]
    w1 = dr.textlength(l1, font=f)
    x = cx - w1 / 2
    sung, rest = l1[:sung_chars], l1[sung_chars:]
    dr.text((x, y1), sung, font=f, fill=(0x0B, 0x17, 0x37), anchor="lm")
    dr.text((x + dr.textlength(sung, font=f), y1), rest, font=f, fill=(0x8A, 0x86, 0xA0), anchor="lm")
    if len(lines) > 1:
        dr.text((cx, y2), lines[1], font=f2, fill=(0xB4, 0xB1, 0xC4), anchor="mm")


def panel(caption, mode, s, lyrics, sung, faces, tab, highlight):
    pad = 14
    top = 22                      # caption room (dp)
    vis = 70                      # part of the visualizer shown (dp)
    pw, ph = (W + 2 * pad) * S, (top + H + vis) * S
    img = Image.new("RGBA", (pw, ph), (0x0B, 0x17, 0x37, 255))
    dr = ImageDraw.Draw(img)
    dr.text((pad * S, 4 * S), caption, font=font(FONT_BOLD, 11 * S), fill=(0xFF, 0xFF, 0xFF))
    ox, oy = pad * S, top * S     # stack origin
    # faint frame of the 104 dp lyrics stack and the visualizer below, for reference
    dr.rectangle((ox, oy, ox + W * S - 1, oy + H * S - 1), outline=(0x24, 0x33, 0x5E))
    bubble = render(mode, s)
    img.alpha_composite(bubble, (ox, oy + BLOCK_Y * S))
    # tab block: 76 x 24 dp at x = -104, y = -37 from the stack centre (164, 52)
    img.alpha_composite(tab, (ox + int((CX - 104 - 38) * S), oy + int((52 - 37 - 12) * S)))
    if lyrics:
        draw_lyrics(img, ox, oy, lyrics, sung)
    else:
        dr = ImageDraw.Draw(img)
        dr.text((ox + CX * S, oy + 51 * S), "( humming\u2026 \u266a )", font=font(FONT_SYM, 13 * S), fill=(0x0B, 0x17, 0x37), anchor="mm")
    # girls: 52 dp portraits centred 34 dp below the visualizer top (y = -14 in a 96 dp stack)
    for i, xg in enumerate(GIRLS):
        c = (ox + (CX + xg) * S, oy + (H + 34) * S)
        r = 26 * S
        speaking = highlight == "all" or highlight == i
        if speaking:
            dr = ImageDraw.Draw(img)
            dr.ellipse((c[0] - r - 5 * S, c[1] - r - 5 * S, c[0] + r + 5 * S, c[1] + r + 5 * S), outline=(0xD7, 0x26, 0x3D), width=2 * S)
        face = faces[i]
        if face is not None:
            img.alpha_composite(face, (int(c[0] - r), int(c[1] - r)))
        else:
            dr = ImageDraw.Draw(img)
            dr.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(0x2F, 0x6F, 0xE0), outline="white", width=2 * S)
            dr.text(c, str(i + 1), font=font(FONT_BOLD, 18 * S), fill="white", anchor="mm")
    return img


def make_preview(path, faces_dir):
    faces = [portrait(os.path.join(faces_dir, f"leader{i + 1}.png"), 52 * S) if faces_dir else None for i in range(4)]
    tab = make_tab()
    samples = [
        ("Girl 1 sings (tail on x = -126)", "solo", 0, ["We run past the school gate", "shouting louder than the bell"], 11, 0),
        ("Girl 2 sings (tail on x = -42)", "solo", 1, ["Blue spheres rolling in the sky", "catch them if you can"], 16, 1),
        ("Girl 3 sings (tail on x = 42)", "solo", 2, ["Red armband, white uniform", "nobody tells us how to dance"], 8, 2),
        ("Girl 4 sings (tail on x = 126)", "solo", 3, ["Turn it up, turn it up", "the whole class is singing now"], 20, 3),
        ("Every 5th turn: everyone shouts", "all", 0, ["SEISHUN! ONE MORE TIME!", "We run past the school gate"], 9, "all"),
        ("No synced lyrics / intro: thought bubble", "thought", 1, None, 0, 1),
    ]
    panels = [panel(*smp[:3], smp[3], smp[4], faces, tab, smp[5]) for smp in samples]
    pw, ph = panels[0].size
    gap = 6 * S
    sheet = Image.new("RGBA", (pw * 2 + gap, ph * 3 + gap * 2), (0x06, 0x0E, 0x24, 255))
    for k, p in enumerate(panels):
        sheet.alpha_composite(p, ((k % 2) * (pw + gap), (k // 2) * (ph + gap)))
    sheet.convert("RGB").save(path, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="theme/images", help="where bubble_body.png and bubble_tab.png go")
    ap.add_argument("--preview", default=None, help="write the mock-up here (optional)")
    ap.add_argument("--faces", default="theme/images", help="folder with leader1..4.png for the preview")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    render("none").save(os.path.join(a.out, "bubble_body.png"), optimize=True)
    make_tab().save(os.path.join(a.out, "bubble_tab.png"), optimize=True)
    if a.preview:
        make_preview(a.preview, a.faces if os.path.isdir(a.faces) else None)


if __name__ == "__main__":
    main()
