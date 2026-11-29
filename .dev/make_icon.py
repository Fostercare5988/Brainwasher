"""The Brainwasher icon: two arrows chasing each other round: two specs, one active.

Run from the addon folder: python -B .dev/make_icon.py media/Brainwasher-Icon.tga [preview folder]
(Pillow). It writes a 64x64 32-bit TGA, as the 1.12 client reads; with a
preview folder, two enlarged PNGs to look at. The look is the family's
(ActionBars' first): a dark round backdrop, the addons' orange, the part that
matters lit."""
import math
import sys
from PIL import Image, ImageDraw, ImageFilter

S = 256
ORANGE, ORANGE_HI, ORANGE_LO = (255, 158, 56), (255, 214, 150), (178, 110, 39)
DIM, DIM_HI, DIM_LO = (120, 92, 66), (170, 140, 110), (84, 64, 46)
BLACK = (0, 0, 0, 255)


def swap(d, g):  # two specs: two arrows chasing each other round, one lit
    box = (58, 58, 198, 198)
    for start, lit in ((200, True), (20, False)):
        col = ORANGE if lit else DIM
        d.arc(box, start, start + 130, fill=BLACK, width=34)
        d.arc((62, 62, 194, 194), start + 2, start + 128, fill=col, width=26)
        if lit:
            g.arc(box, start, start + 130, fill=(255, 158, 56, 150), width=40)
        end = math.radians(start + 130)
        cx, cy, r = 128 + 66 * math.cos(end), 128 + 66 * math.sin(end), 66
        tx, ty = -math.sin(end), math.cos(end)   # tangent (clockwise in screen space)
        nx, ny = math.cos(end), math.sin(end)
        tip = (cx + tx * 34, cy + ty * 34)
        a = (cx + nx * 28 - tx * 4, cy + ny * 28 - ty * 4)
        b = (cx - nx * 28 - tx * 4, cy - ny * 28 - ty * 4)
        d.polygon([(tip[0] + tx * 6, tip[1] + ty * 6), (a[0] + nx * 6, a[1] + ny * 6), (b[0] - nx * 6, b[1] - ny * 6)], fill=BLACK)
        d.polygon([tip, a, b], fill=col)
    d.ellipse((108, 108, 148, 148), fill=BLACK)
    d.ellipse((114, 114, 142, 142), fill=ORANGE_HI)


def render(draw):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse((6, 6, S - 6, S - 6), fill=(12, 10, 8, 235))
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw(ImageDraw.Draw(layer), ImageDraw.Draw(glow))
    out = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(10)))
    out = Image.alpha_composite(out, layer)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((6, 6, S - 6, S - 6), fill=255)
    out.putalpha(Image.composite(out.getchannel("A"), Image.new("L", (S, S), 0), mask))
    return out.resize((64, 64), Image.LANCZOS)


small = render(swap)
small.save(sys.argv[1])
if len(sys.argv) < 3:
    sys.exit()
from pathlib import Path
out_dir = Path(sys.argv[2])
small.resize((256, 256), Image.NEAREST).save(out_dir / "preview_big.png")
# What the minimap shows: 20x20 on a green map.
bg = Image.new("RGBA", (40, 40), (90, 110, 80, 255))
bg.alpha_composite(small.resize((20, 20), Image.LANCZOS), (10, 10))
bg.resize((160, 160), Image.NEAREST).save(out_dir / "preview_minimap.png")
