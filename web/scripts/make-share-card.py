#!/usr/bin/env python3
"""Makes the share card (web/docs/assets/og-card.jpg), the image that Discord,
social networks and messaging apps show under a link to the site.

1200 x 630: the hero photo, full bleed, with the project's title, the raid
and its dates centred at the bottom (small previews crop to the central
square), in the site's fonts (Cormorant Garamond, JetBrains
Mono; SIL Open Font License, downloaded once from the Google Fonts repository
into ~/.cache/crazy-403-fonts). Needs Pillow.

Usage: python3 web/scripts/make-share-card.py
"""

import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WEB = Path(__file__).resolve().parent.parent
PHOTO = WEB / "docs/assets/ia-concept-01.png"
OUT = WEB / "docs/assets/og-card.jpg"
SIZE = (1200, 630)

FONT_CACHE = Path.home() / ".cache/crazy-403-fonts"
FONTS = {
    "serif": "ofl/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf",
    "mono": "ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
}

SAND = (243, 233, 210)
SAND_DIM = (214, 196, 160)
INK = (20, 14, 10)


def font(name, size, weight):
    path = FONT_CACHE / Path(FONTS[name]).name.replace("%5B", "[").replace("%5D", "]")
    if not path.exists():
        FONT_CACHE.mkdir(parents=True, exist_ok=True)
        url = "https://github.com/google/fonts/raw/main/" + FONTS[name]
        urllib.request.urlretrieve(url, path)
    loaded = ImageFont.truetype(str(path), size)
    loaded.set_variation_by_axes([weight])
    return loaded


def spaced(draw, xy, text, fnt, fill, spacing):
    """Text with letter spacing, as the site's small capitals."""
    x, y = xy
    for char in text:
        draw.text((x, y), char, font=fnt, fill=fill)
        x += draw.textlength(char, font=fnt) + spacing
    return x


def main():
    # The photo, full bleed, cropped around the car
    photo = Image.open(PHOTO).convert("RGB")
    scale = max(SIZE[0] / photo.width, SIZE[1] / photo.height)
    photo = photo.resize((round(photo.width * scale), round(photo.height * scale)), Image.LANCZOS)
    left = round((photo.width - SIZE[0]) * 0.62)
    top = round((photo.height - SIZE[1]) * 0.55)
    card = photo.crop((left, top, left + SIZE[0], top + SIZE[1]))

    # A dark veil rising from the bottom, under the text
    veil = Image.new("L", SIZE)
    pixels = veil.load()
    for y in range(SIZE[1]):
        value = round(248 * min(1.0, max(0.0, (y - SIZE[1] * 0.36) / (SIZE[1] * 0.36))) ** 0.85)
        for x in range(SIZE[0]):
            pixels[x, y] = value
    card = Image.composite(Image.new("RGB", SIZE, INK), card, veil)

    # The text, centred: small previews crop the card to its central square
    draw = ImageDraw.Draw(card)
    middle = SIZE[0] / 2

    def centred_spaced(text, y, fnt, fill, spacing):
        width = sum(draw.textlength(c, font=fnt) + spacing for c in text) - spacing
        spaced(draw, (middle - width / 2, y), text, fnt, fill, spacing)

    centred_spaced("CRAZY DUST · 2027", 388, font("mono", 22, 600), (230, 150, 105), 7)
    title = font("serif", 104, 600)
    width = draw.textlength("Crazy 403", font=title, features=["lnum"])
    draw.text((middle - width / 2, 410), "Crazy 403", font=title, fill=SAND, features=["lnum"])
    centred_spaced("14 → 21 NOV. 2027 · MAROC", 556, font("mono", 21, 500), SAND_DIM, 5)

    card.save(OUT, "JPEG", quality=86, optimize=True, progressive=True)
    print(f"{OUT.relative_to(WEB.parent)}: {OUT.stat().st_size // 1024} KiB")


if __name__ == "__main__":
    main()
