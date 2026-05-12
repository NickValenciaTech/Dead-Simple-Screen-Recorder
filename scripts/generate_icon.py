"""
Generate the app icon (red record circle on dark background).
Outputs assets/icon.ico for PyInstaller and assets/icon.png for the tray.
"""

from PIL import Image, ImageDraw

SIZES = [16, 32, 48, 64, 128, 256]
BG_COLOR = (26, 26, 46)       # #1a1a2e
CIRCLE_COLOR = (233, 69, 96)  # #e94560


def create_icon_image(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (*BG_COLOR, 255))
    draw = ImageDraw.Draw(img)
    # Draw centered circle with some padding
    padding = size // 5
    draw.ellipse(
        [padding, padding, size - padding, size - padding],
        fill=(*CIRCLE_COLOR, 255),
    )
    return img


def main():
    import os
    os.makedirs("assets", exist_ok=True)

    # Generate multi-size .ico
    images = [create_icon_image(s) for s in SIZES]
    images[0].save(
        "assets/icon.ico",
        format="ICO",
        sizes=[(s, s) for s in SIZES],
        append_images=images[1:],
    )
    print("Created assets/icon.ico")

    # Also save a 256px PNG for the tray icon
    images[-1].save("assets/icon.png", format="PNG")
    print("Created assets/icon.png")


if __name__ == "__main__":
    main()
