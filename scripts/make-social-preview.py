#!/usr/bin/env python3
"""Draws the image GitHub shows when the repository is shared (Settings → General → Social preview):
the app icon, the name and what it does on the left, and the app itself on the right: the dark menu
bar panel and the dictation pill, taken from the screenshot tests' images in docs/images/dark, on a
dark ground lit with the brand's violet and sky. Writes Resources/social-preview.png (1280x640,
GitHub's recommended size). On a Mac it sets the text in SF Pro, like the app; elsewhere in Inter.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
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


def glow(center: tuple, radius: float, color: tuple, strength: float) -> np.ndarray:
    """A soft round light, as RGB values to add to the ground."""
    y, x = np.mgrid[0:HEIGHT, 0:WIDTH]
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


if __name__ == "__main__":
    main()
