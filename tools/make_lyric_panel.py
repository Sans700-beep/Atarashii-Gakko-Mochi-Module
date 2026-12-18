"""Builds theme/images/lyric_bubble.png: a small manga speech bubble (260x62 dp) with its tail on the left,
pointing at the girl's circle. Run from the repo root: python3 tools/make_lyric_panel.py"""
from PIL import Image, ImageDraw, ImageFilter

K = 12  # px per dp while drawing (4x supersampling of the 3x output)
W, H = 260, 62
NAVY, WHITE, RED = (11, 23, 55, 255), (255, 255, 255, 255), (215, 38, 61, 255)

def bubble(dx, dy, grow):
    m = Image.new("L", (W * K, H * K), 0)
    d = ImageDraw.Draw(m)
    g = grow * K
    d.rounded_rectangle(((14 + dx) * K - g, (2 + dy) * K - g, (254 + dx) * K + g, (54 + dy) * K + g), radius=18 * K + g, fill=255)
    d.polygon([((26 + dx) * K, (18 + dy) * K - g), ((1 + dx) * K - g * 2.4, (34 + dy) * K), ((26 + dx) * K, (40 + dy) * K + g)], fill=255)
    return m

out = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
out.paste(Image.new("RGBA", out.size, RED), (0, 0), bubble(4, 4, 0))      # red drop shadow, like the title card
out.paste(Image.new("RGBA", out.size, NAVY), (0, 0), bubble(0, 0, 0))     # navy outline
out.paste(Image.new("RGBA", out.size, WHITE), (0, 0), bubble(0, 0, -2.5))
out.resize((W * 3, H * 3), Image.LANCZOS).save("theme/images/lyric_bubble.png", optimize=True)
print("lyric_bubble.png")
