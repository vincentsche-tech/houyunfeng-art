#!/usr/bin/env python3
"""Build 1200x630 Open Graph cards (branded, one per page)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1200, 630
PAPER = (247, 244, 238)

TRY_FONTS = [
    "C:/Windows/Fonts/georgia.ttf",
    "C:/Windows/Fonts/times.ttf",
    "C:/Windows/Fonts/arial.ttf",
]


def font(size):
    for p in TRY_FONTS:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def cover(im, w, h, p=0.42):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    left = (im.width - w) // 2
    top = int((im.height - h) * p)
    return im.crop((left, top, left + w, top + h))


def tracked(draw, xy, text, f, fill, tracking=0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + tracking


def card(img_path, out_path, label="", p=0.42):
    base = cover(Image.open(img_path).convert("RGB"), W, H, p)

    # soft darkening at the bottom so the wordmark reads on any image
    grad = Image.new("L", (1, 200), 0)
    for i in range(200):
        grad.putpixel((0, i), int(190 * (i / 199) ** 2))
    grad = grad.resize((W, 200))
    black = Image.new("RGB", (W, 200), (16, 18, 17))
    base.paste(Image.composite(black, base.crop((0, H - 200, W, H)), grad), (0, H - 200))

    d = ImageDraw.Draw(base)
    tracked(d, (64, H - 96), "HOU YUNFENG", font(21), (245, 242, 236), 7)
    if label:
        f = font(19)
        w = d.textlength(label, font=f)
        d.text((W - 64 - w, H - 92), label, font=f, fill=(226, 220, 208))
    base.save(out_path, "JPEG", quality=86, optimize=True, progressive=True)
    print("  ", os.path.basename(out_path), os.path.getsize(out_path) // 1024, "KB")


def main():
    out = os.path.join(ROOT, "assets", "img", "og")
    os.makedirs(out, exist_ok=True)
    src = os.path.join(ROOT, "assets", "img")

    card(f"{src}/works/001-wall-1500.webp", f"{out}/home.jpg", "Whispers of Light")
    card(f"{src}/works/006-crop-1600.webp", f"{out}/works.jpg", "The 2026 series")
    card(f"{src}/studio/portrait-1400.webp", f"{out}/about.jpg", "Hou Yunfeng")
    card(f"{src}/studio/maoxuhui-hou-1440.webp", f"{out}/lineage.jpg", "Lineage", 0.08)
    card(f"{src}/works/004-wall-1500.webp", f"{out}/commissions.jpg", "Commissions")
    card(f"{src}/works/003-crop-1600.webp", f"{out}/contact.jpg", "Inquire")

    pairs = [
        ("001", "Whispers of Light"),
        ("002", "Whispers of Light No. 2"),
        ("003", "Whispers of Light No. 3"),
        ("004", "Gathering Azure"),
        ("005", "Rose Drift"),
        ("006", "Soft Rose Light"),
        ("007", "Drifting Gleam"),
    ]
    for wid, title in pairs:
        card(f"{src}/works/{wid}-wall-1500.webp", f"{out}/{wid}.jpg", title)


if __name__ == "__main__":
    main()
