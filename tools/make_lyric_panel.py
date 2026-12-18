"""Builds theme/images/lyric_bubble.png: a round manga speech bubble (208x112 dp) whose tail drops to the
lower left, where the girl's sphere sits. Run from the repo root: python3 tools/make_lyric_panel.py
The lyrics box in the manifest is the rectangle inscribed in the ellipse (80% of its width, 60% of its height)."""
import numpy as np
from PIL import Image, ImageDraw

K = 12  # px per dp while drawing (4x supersampling of the 3x output)
W, H = 208, 112
CX, CY, A, B = 112, 53, 94, 50  # ellipse centre and radii, in dp
NAVY, WHITE = (11, 23, 55, 255), (255, 255, 255, 255)

def bubble(dx, dy, grow):
    m = Image.new("L", (W * K, H * K), 0)
    d = ImageDraw.Draw(m)
    g = grow
    d.ellipse(((CX - A - g + dx) * K, (CY - B - g + dy) * K, (CX + A + g + dx) * K, (CY + B + g + dy) * K), fill=255)
    # the tail: its base well inside the ellipse so the outline runs unbroken around the joint
    d.polygon([((40 + dx) * K, (56 + dy) * K), ((2 + dx) * K, (96 + dy) * K), ((58 + dx) * K, (80 + dy) * K)], fill=255)
    return m

def erode(mask, r):
    # shrink the whole shape by r px, so body and tail get the same outline width
    a = np.asarray(mask)
    for axis in (0, 1):
        b = a.copy()
        for k in range(1, r + 1):
            b = np.minimum(b, np.roll(a, k, axis))
            b = np.minimum(b, np.roll(a, -k, axis))
        a = b
    return Image.fromarray(a)

assert ((40 - CX) / A) ** 2 + ((56 - CY) / B) ** 2 < 1 and ((58 - CX) / A) ** 2 + ((80 - CY) / B) ** 2 < 1

out = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
out.paste(Image.new("RGBA", out.size, NAVY), (0, 0), bubble(0, 0, 0))     # navy outline
out.paste(Image.new("RGBA", out.size, WHITE), (0, 0), erode(bubble(0, 0, 0), int(2.5 * K)))
out.resize((W * 3, H * 3), Image.LANCZOS).save("theme/images/lyric_bubble.png", optimize=True)
print("lyric_bubble.png")
