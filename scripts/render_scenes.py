#!/usr/bin/env python3
"""Compose the two pictures with the repoville city: the header and the repoville poster.

    pip install pillow
    python3 scripts/render_scenes.py <night.png> <day.png>

Both inputs are 1700 x 900 screenshots of the public repoville demo; docs/MAINTAINING.md says how to take them.
"""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "posters"
# dusk, from the top of the picture down to the horizon behind the houses
SKY = [(0.0, (12, 17, 52)), (0.30, (45, 42, 110)), (0.52, (140, 74, 134)), (0.70, (238, 138, 104)), (1.0, (255, 196, 120))]


def font(name: str, size: int):
    return ImageFont.truetype(str(ROOT / "fonts" / f"{name}.ttf"), size)


def gradient(size, stops):
    strip = Image.new("RGB", (1, size[1]))
    for y in range(size[1]):
        t = y / (size[1] - 1)
        (a, ca), (b, cb) = next((p, q) for p, q in zip(stops, stops[1:]) if t <= q[0])
        k = (t - a) / (b - a)
        strip.putpixel((0, y), tuple(round(u + (v - u) * k) for u, v in zip(ca, cb)))
    return strip.resize(size)


def replace_sky(im, sky, tolerance: int):
    """Swap the flat background colour of the screenshot for the sky."""
    diff = ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((5, 5))))
    r, g, b = diff.split()
    mask = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 0 if v <= tolerance else 255)
    # dark walls can match the background: only what is connected to the top edge is sky
    flood = mask.copy()
    ImageDraw.floodfill(flood, (5, 5), 128)
    return Image.composite(sky, im, flood.point(lambda v: 255 if v == 128 else 0))


def spaced(draw, xy, s, f, fill, tracking):
    x, y = xy
    for a, b in zip(s, s[1:] + " "):
        draw.text((x, y), a, font=f, fill=fill)
        x += f.getlength(a + b) - f.getlength(b) + tracking


def save(im, name: str, radius: int, pad: int = 0):
    mask = Image.new("L", (im.width * 4, im.height * 4))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), radius * 4, fill=255)
    im.putalpha(mask.resize(im.size, Image.LANCZOS))
    if pad:
        framed = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
        framed.paste(im, (pad, pad))
        im = framed
    im.save(OUT / name, quality=88, method=6)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    night, day = (Image.open(p).convert("RGB") for p in sys.argv[1:3])

    night = night.crop((0, 0, 1700, 640))
    city = ImageEnhance.Brightness(night).enhance(1.35)
    scene = replace_sky(night, gradient(night.size, SKY), 3)
    sky_only = ImageChops.difference(scene, night).convert("L").point(lambda v: 255 if v else 0)
    hero = Image.composite(scene, city, sky_only)
    d = ImageDraw.Draw(hero)
    spaced(d, (56, 40), "Maximilian Feix", font("Geist-SemiBold", 164), "#FFFFFF", -7)
    save(hero, "header.webp", 28)

    # poster: 840 x 600, twice the size it is shown at
    poster = Image.new("RGB", (840, 600), "#F2DCC0")
    crop = replace_sky(day, Image.new("RGB", day.size, "#F2DCC0"), 3).crop((330, 90, 1700, 640)).resize((984, 395), Image.LANCZOS)
    poster.paste(crop, (-144, 205))
    d = ImageDraw.Draw(poster)
    spaced(d, (48, 36), "repoville", font("Geist-SemiBold", 64), "#14172F", -1.6)
    d.text((48, 122), "Any Git repository as a city.\nThis is its own code.", font=font("Geist-Regular", 32), fill="#14172F", spacing=8)
    save(poster, "repoville.webp", 28, pad=10)
    return 0


if __name__ == "__main__":
    sys.exit(main())
