#!/usr/bin/env python3
"""Draws the images that show Murmur off the Mac, from the screenshot tests' images in docs/images:

- Resources/social-preview.png (1280x640, GitHub's recommended size), the card GitHub shows when the
  repository is shared (Settings → General → Social preview): the icon, the name and what it does,
  and the dark menu bar panel and pill, on a dark ground lit with the brand's violet and sky.
- docs/images/hero.png and docs/images/dark/hero.png, the README's opening picture in each
  appearance: a desktop with the menu bar, the pill under it, the panel open below Murmur's icon, the
  widget and the offer to take notes, laid out the way the app places them.

Run it after scripts/update-screenshots.sh. On a Mac the text is SF Pro, like the app; elsewhere Inter.
"""
from pathlib import Path

import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
WIDTH, HEIGHT = 1280, 640
# Theme.violet and Theme.sky in Sources/MurmurWidgetViews/Theme.swift.
VIOLET, SKY = (124, 92, 255), (45, 170, 255)
FONTS = {
    "bold": ["/System/Library/Fonts/SFNS.ttf", "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "medium": ["/System/Library/Fonts/SFNS.ttf", "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "regular": ["/System/Library/Fonts/SFNS.ttf", "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
}
# SF Pro is one variable font; these are its named instances.
SF_WEIGHTS = {"bold": b"Bold", "medium": b"Medium", "regular": b"Regular"}


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    for path in FONTS[weight]:
        if Path(path).exists():
            face = ImageFont.truetype(path, size)
            if path.endswith("SFNS.ttf"):
                try:
                    face.set_variation_by_name(SF_WEIGHTS[weight])
                except (OSError, ValueError):
                    pass
            return face
    return ImageFont.load_default()


def glow(center: tuple, radius: float, color: tuple, strength: float, size: tuple = (WIDTH, HEIGHT)) -> np.ndarray:
    """A soft round light, as RGB values to add to the ground."""
    y, x = np.mgrid[0:size[1], 0:size[0]]
    falloff = np.exp(-(((x - center[0]) ** 2 + (y - center[1]) ** 2) / (2 * radius ** 2)))
    return falloff[..., None] * np.array(color) * strength


def shadowed(image: Image.Image, canvas: Image.Image, at: tuple, blur: int = 28, opacity: int = 150):
    """Pastes `image` with a soft shadow under it, the way macOS draws a floating panel."""
    shadow = Image.new("RGBA", (image.width + blur * 4, image.height + blur * 4), (0, 0, 0, 0))
    alpha = image.getchannel("A").point(lambda a: opacity if a > 8 else 0)
    shadow.paste((0, 0, 0, 255), (blur * 2, blur * 2 + blur // 2), alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(shadow, (at[0] - blur * 2, at[1] - blur * 2))
    canvas.alpha_composite(image, at)


def main() -> None:
    ground = np.zeros((HEIGHT, WIDTH, 3))
    ground[:] = (12, 11, 20)
    ground += glow((1010, 250), 300, VIOLET, 0.34)
    ground += glow((1160, 600), 260, SKY, 0.22)
    ground += glow((120, 60), 360, VIOLET, 0.10)
    canvas = Image.fromarray(np.clip(ground, 0, 255).astype("uint8")).convert("RGBA")

    panel = Image.open(ROOT / "docs/images/dark/menu-ready.png").convert("RGBA")
    panel_x = WIDTH - panel.width - 110
    shadowed(panel, canvas, (panel_x, (HEIGHT - panel.height) // 2))

    x = 96
    icon = Image.open(ROOT / "Resources/AppIcon.png").convert("RGBA").resize((104, 104), Image.LANCZOS)
    shadowed(icon, canvas, (x - 6, 92), blur=14, opacity=120)

    draw = ImageDraw.Draw(canvas)
    lines = [((x - 4, 214), "Murmur", font("bold", 104), (255, 255, 255)),
             ((x, 360), "Dictation and meeting notes for the Mac.", font("medium", 34), (236, 234, 245)),
             ((x, 410), "Free and open source. Runs on your Mac.", font("regular", 26), (168, 163, 190))]
    for at, text, face, color in lines:
        if at[0] + draw.textlength(text, font=face) > panel_x - 40:
            raise SystemExit(f"\"{text}\" runs into the panel; shorten it.")
        draw.text(at, text, font=face, fill=color)

    pill = Image.open(ROOT / "docs/images/dark/pill-hands-free-words.png").convert("RGBA")
    shadowed(pill, canvas, (x - 4, 492), blur=16, opacity=170)

    canvas.convert("RGB").save(ROOT / "Resources/social-preview.png", optimize=True)
    print(f"Wrote Resources/social-preview.png ({WIDTH}x{HEIGHT})")
    for appearance in ("light", "dark"):
        hero(appearance)


def bars(draw: ImageDraw.ImageDraw, left: int, middle: int, height: int, color: tuple) -> int:
    """Murmur's menu bar icon: the 13 bars of Brand.barHeights. Returns where it ends."""
    from brand import HEIGHTS
    x = left
    for level in HEIGHTS:
        half = max(1.0, level * height / 2)
        draw.rounded_rectangle((x, middle - half, x + 2, middle + half), radius=1, fill=color)
        x += 4
    return x


# The screenshot tests show the widget and the call banner in an ordinary window so they can be
# captured; on a desktop neither has a title bar.
TITLE_BAR = 32


def without_title_bar(image: Image.Image, radius: int) -> Image.Image:
    """The window's content without its title bar, with the rounded corners macOS gives it."""
    content = image.crop((0, TITLE_BAR, image.width, image.height))
    mask = Image.new("L", content.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, content.width - 1, content.height - 1), radius=radius, fill=255)
    alpha = Image.fromarray(np.minimum(np.array(content.getchannel("A")), np.array(mask)))
    content.putalpha(alpha)
    return content


def hero(appearance: str) -> None:
    """The README's opening picture: the app on a desktop, in one appearance."""
    width, height = 1000, 600
    dark = appearance == "dark"
    folder = ROOT / "docs/images" / ("dark" if dark else "")
    ground = np.zeros((height, width, 3))
    if dark:
        ground[:] = (14, 12, 24)
        ground += glow((780, 260), 280, VIOLET, 0.30)[:height, :width]
        ground += glow((140, 520), 300, SKY, 0.16)[:height, :width]
    else:
        ground[:] = (238, 236, 250)
        ground += glow((780, 260), 300, (255, 255, 255), 0.06)[:height, :width]
        ground -= glow((140, 520), 320, (110, 60, 0), 0.10)[:height, :width]
        ground -= glow((820, 120), 260, (60, 90, 0), 0.10)[:height, :width]
    desktop = Image.fromarray(np.clip(ground, 0, 255).astype("uint8")).convert("RGBA")

    # The menu bar, with Murmur's icon and the clock on the right.
    bar = Image.new("RGBA", (width, 30), (0, 0, 0, 110) if dark else (255, 255, 255, 150))
    desktop.alpha_composite(bar)
    draw = ImageDraw.Draw(desktop)
    ink = (255, 255, 255) if dark else (30, 30, 36)
    clock = "Tue 9:41"
    clock_font = font("medium", 14)
    clock_x = width - 24 - draw.textlength(clock, font=clock_font)
    draw.text((clock_x, 7), clock, font=clock_font, fill=ink)
    icon_left = int(clock_x) - 28 - 13 * 4
    bars(draw, icon_left, 15, 14, ink)

    def place(name: str, at: tuple, blur: int = 22, opacity: int = 120, frameless: int = 0):
        image = Image.open(folder / f"{name}.png").convert("RGBA")
        if frameless:
            image = without_title_bar(image, radius=frameless)
        shadowed(image, desktop, at, blur=blur, opacity=opacity if dark else opacity // 2)
        return image

    pill = Image.open(folder / "pill-hands-free-words.png")
    place("pill-hands-free-words", ((width - pill.width) // 2, 44), blur=14)
    panel = Image.open(folder / "menu-ready.png")
    place("menu-ready", (min(width - panel.width - 16, icon_left - 150), 104))
    place("widget-medium", (64, 150), frameless=18)
    place("call-offer", (52, 380), frameless=14)

    desktop.convert("RGB").save(folder / "hero.png", optimize=True)
    print(f"Wrote {(folder / 'hero.png').relative_to(ROOT)} ({width}x{height})")


if __name__ == "__main__":
    main()
