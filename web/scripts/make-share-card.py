#!/usr/bin/env python3
"""Makes the share images, the pictures that Discord, social networks and
messaging apps show under a link to the site (see overrides/main.html).

- web/docs/assets/og-card.png, 1200 x 630, for large previews (Discord, X,
  Facebook): the hero photo, full bleed, with the title and the raid's dates
  centred at the bottom. Saved as PNG on purpose, well over 600 KB: WhatsApp
  is said to take the first og:image under 600 KB (not documented), so it
  skips this one and takes the square below.
- web/docs/assets/og-card-square.jpg, 630 x 630, for small previews
  (WhatsApp): the whole car above a dark panel with the title.

Fonts: Cormorant Garamond and JetBrains Mono (SIL Open Font License),
downloaded once from the Google Fonts repository into ~/.cache/crazy-403-fonts.
Needs Pillow (with raqm, for lining figures).

Usage: python3 web/scripts/make-share-card.py
"""

import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WEB = Path(__file__).resolve().parent.parent
PHOTO = WEB / "docs/assets/ia-concept-01.png"
LARGE = WEB / "docs/assets/og-card.png"
SQUARE = WEB / "docs/assets/og-card-square.jpg"
LARGE_SIZE = (1200, 630)
SQUARE_SIZE = 630
WHATSAPP_LIMIT = 600 * 1024
CAR_CENTRE = 0.49  # horizontal centre of the car in the photo, 0 to 1

FONT_CACHE = Path.home() / ".cache/crazy-403-fonts"
FONTS = {
    "serif": "ofl/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf",
    "mono": "ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
}

SAND = (243, 233, 210)
SAND_DIM = (214, 196, 160)
ORANGE = (201, 113, 68)
ORANGE_LIGHT = (230, 150, 105)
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


def spaced_width(draw, text, fnt, spacing):
    return sum(draw.textlength(char, font=fnt) + spacing for char in text) - spacing


def vertical_fade(size, start, span, exponent, strength=255):
    """A mask, transparent above `start`, opaque from `start + span` down."""
    width, height = size
    mask = Image.new("L", size)
    pixels = mask.load()
    for y in range(height):
        value = round(strength * min(1.0, max(0.0, (y - start) / span)) ** exponent)
        for x in range(width):
            pixels[x, y] = value
    return mask


def large_card(photo):
    width, height = LARGE_SIZE
    scale = max(width / photo.width, height / photo.height)
    full = photo.resize((round(photo.width * scale), round(photo.height * scale)), Image.LANCZOS)
    left = round((full.width - width) * 0.62)
    top = round((full.height - height) * 0.55)
    card = full.crop((left, top, left + width, top + height))
    veil = vertical_fade(LARGE_SIZE, height * 0.36, height * 0.36, 0.85, 248)
    card = Image.composite(Image.new("RGB", LARGE_SIZE, INK), card, veil)

    draw = ImageDraw.Draw(card)
    middle = width / 2
    tag = font("mono", 22, 600)
    spaced(draw, (middle - spaced_width(draw, "CRAZY DUST · 2027", tag, 7) / 2, 388),
           "CRAZY DUST · 2027", tag, ORANGE_LIGHT, 7)
    title = font("serif", 104, 600)
    title_width = draw.textlength("Crazy 403", font=title, features=["lnum"])
    draw.text((middle - title_width / 2, 410), "Crazy 403", font=title, fill=SAND,
              features=["lnum"])
    dates = font("mono", 21, 500)
    line = "14 → 21 NOV. 2027 · MAROC"
    spaced(draw, (middle - spaced_width(draw, line, dates, 5) / 2, 556), line, dates, SAND_DIM, 5)
    return card


def square_card(photo):
    side = SQUARE_SIZE
    card = Image.new("RGB", (side, side), INK)
    car = photo.resize((side + 60, round(photo.height * (side + 60) / photo.width)), Image.LANCZOS)
    card.paste(car, (round(side / 2 - car.width * CAR_CENTRE), -40))
    fade = vertical_fade((side, side), 300, 130, 1.3)
    card = Image.composite(Image.new("RGB", (side, side), INK), card, fade)

    draw = ImageDraw.Draw(card)
    x0 = 48
    spaced(draw, (x0, 420), "CRAZY DUST · 2027", font("mono", 20, 600), ORANGE, 6)
    draw.text((x0 - 3, 440), "Crazy 403", font=font("serif", 92, 600), fill=SAND,
              features=["lnum"])
    draw.line((x0, 560, x0 + 90, 560), fill=ORANGE, width=3)
    spaced(draw, (x0, 578), "14 → 21 NOV. 2027 · MAROC", font("mono", 17, 500), SAND_DIM, 4)
    return card


def main():
    photo = Image.open(PHOTO).convert("RGB")
    large_card(photo).save(LARGE, "PNG")
    square_card(photo).save(SQUARE, "JPEG", quality=88, optimize=True, progressive=True)
    for path in (LARGE, SQUARE):
        print(f"{path.relative_to(WEB.parent)}: {path.stat().st_size // 1024} KiB")
    if LARGE.stat().st_size <= WHATSAPP_LIMIT:
        raise SystemExit(f"{LARGE.name} must weigh more than 600 KB, or WhatsApp takes it")
    if SQUARE.stat().st_size >= WHATSAPP_LIMIT:
        raise SystemExit(f"{SQUARE.name} must weigh less than 600 KB, or WhatsApp skips it")


if __name__ == "__main__":
    main()
