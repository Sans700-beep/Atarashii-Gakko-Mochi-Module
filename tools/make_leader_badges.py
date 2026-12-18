"""Builds theme/images/leader1..4.png: sailor-uniform badges from assets/personaje_1..4.png.
Run from the repo root: python3 tools/make_leader_badges.py"""
from PIL import Image, ImageDraw

S = 240          # 3x of the 80dp they are drawn at
K = 4            # supersampling for smooth edges
NAVY, WHITE, RED = (11, 23, 55, 255), (255, 255, 255, 255), (215, 38, 61, 255)

def disc(size, box, fill):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse(box, fill=255)
    return m, fill

for i in range(1, 5):
    big = S * K
    out = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    def ring(inset, color):
        layer = Image.new("RGBA", (big, big), color)
        m = Image.new("L", (big, big), 0)
        ImageDraw.Draw(m).ellipse((inset, inset, big - 1 - inset, big - 1 - inset), fill=255)
        out.paste(layer, (0, 0), m)
    u = big / 100.0
    ring(0, RED)            # armband red rim
    ring(2.2 * u, WHITE)    # white edge
    ring(4.0 * u, NAVY)     # navy collar
    ring(8.6 * u, WHITE)    # sailor stripe
    ring(10.0 * u, NAVY)    # navy collar
    ring(13.0 * u, WHITE)   # face disc
    # portrait, cropped square to its content and fitted inside the face disc
    src = Image.open(f"assets/personaje_{i}.png").convert("RGBA")
    w, h = src.size
    side = min(w, h)
    src = src.crop(((w - side) // 2, 0, (w - side) // 2 + side, side))
    inner = int(big - 2 * 13.0 * u)
    src = src.resize((inner, inner), Image.LANCZOS)
    m = Image.new("L", (inner, inner), 0)
    ImageDraw.Draw(m).ellipse((0, 0, inner - 1, inner - 1), fill=255)
    m = Image.composite(src.getchannel("A"), Image.new("L", (inner, inner), 0), m)
    off = int(13.0 * u)
    out.paste(src, (off, off), m)
    out.resize((S, S), Image.LANCZOS).save(f"theme/images/leader{i}.png", optimize=True)
    print("leader", i)

# impact ring for the 4.4.1 visualizer: a white ring with manga-style shock ticks around it
import math
big = 240 * 4
ring = Image.new("RGBA", (big, big), (0, 0, 0, 0))
dr = ImageDraw.Draw(ring)
c = big / 2
r = big * 0.36
dr.ellipse((c - r, c - r, c + r, c + r), outline=(255, 255, 255, 255), width=int(big * 0.022))
for k in range(16):
    a = k * math.tau / 16 + (0.1 if k % 2 else 0)
    r0, r1 = big * 0.41, big * (0.49 if k % 2 else 0.46)
    w = big * 0.018
    p = [(c + math.cos(a) * r0 + math.cos(a + math.pi / 2) * w, c + math.sin(a) * r0 + math.sin(a + math.pi / 2) * w),
         (c + math.cos(a) * r0 - math.cos(a + math.pi / 2) * w, c + math.sin(a) * r0 - math.sin(a + math.pi / 2) * w),
         (c + math.cos(a) * r1, c + math.sin(a) * r1)]
    dr.polygon(p, fill=(255, 255, 255, 255))
ring.resize((240, 240), Image.LANCZOS).save("theme/images/impact.png", optimize=True)
print("impact ring")
