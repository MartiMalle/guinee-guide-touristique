"""Draw the app icons (icon-192.png, icon-512.png) and the share preview (og.jpg) for GitHub Pages."""
import pathlib

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
INK, GOLD, IVORY = (8, 12, 10), (201, 165, 92), (242, 236, 223)
FLAG = [(206, 17, 38), (252, 209, 22), (0, 148, 96)]
FONT = "/System/Library/Fonts/Helvetica.ttc"


def icon(size):
    img = Image.new("RGB", (size, size), INK)
    d = ImageDraw.Draw(img)
    m = size * 0.2  # safe zone for maskable icons
    d.ellipse([m, m, size - m, size - m], outline=GOLD, width=max(2, size // 90))
    f = ImageFont.truetype(FONT, int(size * 0.34), index=0)
    d.text((size / 2, size * 0.49), "G", font=f, fill=IVORY, anchor="mm")
    bw, bh, y = size * 0.06, size * 0.018, size * 0.66
    for k, c in enumerate(FLAG):
        x = size / 2 + (k - 1) * bw * 1.15 - bw / 2
        d.rectangle([x, y, x + bw, y + bh], fill=c)
    img.save(ROOT / f"icon-{size}.png", optimize=True)


def og():
    src = Image.open(ROOT / "assets" / "cover.jpg").convert("RGB")
    w, h = 1200, 630
    s = max(w / src.width, h / src.height)
    src = src.resize((round(src.width * s), round(src.height * s)), Image.LANCZOS)
    x, y = (src.width - w) // 2, (src.height - h) // 2
    img = src.crop((x, y, x + w, y + h))
    shade = Image.new("RGB", (w, h), INK)
    mask = Image.linear_gradient("L").resize((w, h))  # 0 at the top, 255 at the bottom
    img = Image.composite(shade, img, mask.point(lambda v: int(min(255, v * 1.5) * 0.85)))
    d = ImageDraw.Draw(img)
    d.text((70, 380), "GUINÉE", font=ImageFont.truetype(FONT, 96, index=0), fill=IVORY)
    d.text((74, 492), "LA PERLE DE L'AFRIQUE DE L'OUEST · GUIDE TOURISTIQUE", font=ImageFont.truetype(FONT, 24, index=0), fill=GOLD)
    for k, c in enumerate(FLAG):
        d.rectangle([74 + k * 30, 350, 74 + k * 30 + 24, 356], fill=c)
    img.save(ROOT / "og.jpg", quality=82, optimize=True)


if __name__ == "__main__":
    icon(192)
    icon(512)
    og()
    print("icons and og.jpg written")
