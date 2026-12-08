#!/usr/bin/env python3
"""Build web-ready image derivatives for the Hou Yunfeng site.

Source of truth stays in D:/BaiduNetdiskDownload/资料素材 — this script only
reads from it (never from 证件照片) and writes into assets/img/.
"""
import json
import os
import sys
from PIL import Image

SRC = "D:/BaiduNetdiskDownload/资料素材/在售作品照片"
PORTRAIT_SRC = "D:/BaiduNetdiskDownload/资料素材/个人照片"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "img")

# work -> {role: filename}
PICKS = {
    "001": {
        "face": "06.jpg",
        "wall": "07.jpg",
        "detail": "IMG_20261106_112055.jpg",
        "back": "IMG_20261204_151136.jpg",
    },
    "002": {
        "face": "02c75e80-cb92-454b-8342-08cff16208e0 拷贝.jpg",
        "wall": "IMG_20261106_100044.jpg",
        "detail": "IMG_20261106_102202.jpg",
        "back": "IMG_20261204_151233.jpg",
    },
    "003": {
        "face": "5b9d4427-2aa8-4465-ac67-67747186a90c 拷贝.jpg",
        "wall": "IMG_20261106_100254.jpg",
        "detail": "IMG_20261106_112151.jpg",
        "back": "IMG_20261204_151309.jpg",
    },
    "004": {
        "face": "01.jpg",
        "wall": "03.jpg",
        "detail": "IMG_20261106_102411.jpg",
        "back": "IMG_20261204_151611.jpg",
    },
    "005": {
        "face": "38c96842-06f1-4b4a-83f9-b0e836019ebd 拷贝.jpg",
        "wall": "IMG_20261120_131719.jpg",
        "detail": "IMG_20261120_131735.jpg",
        "back": "IMG_20261204_152208.jpg",
    },
    "006": {
        "face": "d4723eb1-5950-4b8d-a629-ffca3e9c4a4c 拷贝.jpg",
        "wall": "IMG_20261120_131528.jpg",
        "detail": "IMG_20261120_131600.jpg",
        "back": "IMG_20261204_151915.jpg",
    },
    "007": {
        "face": "d0b2a07e-5a8b-4ae0-9a65-e3a040240f0f 拷贝.jpg",
        "wall": "1195c602-284c-444e-9f2b-490f63eb820e 拷贝.jpg",
        "detail": "IMG_20261129_114803.jpg",
        "back": "IMG_20261204_151354.jpg",
    },
}

PORTRAITS = {
    "portrait": "IMG_20261018_120405.jpg",       # facing camera, arms open
    "about-portrait": "mmexport1795836633270.jpg",  # spraying, side profile
    "studio-1": "mmexport1795836650251.jpg",     # airbrushing, mask, window light
    "studio-2": "mmexport1795836678497.jpg",     # side profile with airbrush
    "studio-3": "mmexport1795836758108.jpg",     # masking the canvas
}

# role -> list of target widths
SIZES = {
    "face": [1600, 900, 480],
    "wall": [1500, 900],
    "detail": [1300, 800],
    "back": [1000, 600],
    "portrait": [1400, 700],
    "about-portrait": [1400, 700],
    "studio-1": [1500, 800],
    "studio-2": [1500, 800],
    "studio-3": [1500, 800],
}

QUALITY = 80


def flatten(im):
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        return bg
    return im.convert("RGB")


def resize(im, width):
    if im.width <= width:
        return im.copy()
    h = round(im.height * width / im.width)
    return im.resize((width, h), Image.LANCZOS)


def emit(im, outdir, stem, widths, with_color=True):
    """Write webp at each width; return metadata for srcset + LQIP colour."""
    meta = {"width": im.width, "height": im.height, "variants": [], "color": None}
    if with_color:
        small = im.copy()
        small.thumbnail((1, 1))
        meta["color"] = "#%02x%02x%02x" % small.getpixel((0, 0))
    for w in widths:
        r = resize(im, w)
        name = f"{stem}-{w}.webp"
        r.save(os.path.join(outdir, name), "WEBP", quality=QUALITY, method=6)
        meta["variants"].append({"w": r.width, "h": r.height, "file": name})
    return meta


def main():
    manifest = {}
    total = 0
    for wid, roles in PICKS.items():
        outdir = os.path.join(OUT, "works")
        os.makedirs(outdir, exist_ok=True)
        manifest[wid] = {}
        for role, fname in roles.items():
            path = os.path.join(SRC, wid, fname)
            if not os.path.exists(path):
                print(f"MISSING {path}", file=sys.stderr)
                continue
            im = flatten(Image.open(path))
            meta = emit(im, outdir, f"{wid}-{role}", SIZES[role])
            meta["source"] = fname
            manifest[wid][role] = meta
            total += len(meta["variants"])
            print(f"  {wid}/{role:6s} {im.width}x{im.height} -> {[v['w'] for v in meta['variants']]}")

    outdir = os.path.join(OUT, "studio")
    os.makedirs(outdir, exist_ok=True)
    manifest["studio"] = {}
    for role, fname in PORTRAITS.items():
        path = os.path.join(PORTRAIT_SRC, fname)
        if not os.path.exists(path):
            print(f"MISSING {path}", file=sys.stderr)
            continue
        im = flatten(Image.open(path))
        meta = emit(im, outdir, role, SIZES[role])
        meta["source"] = fname
        manifest["studio"][role] = meta
        total += len(meta["variants"])
        print(f"  studio/{role:10s} {im.width}x{im.height} -> {[v['w'] for v in meta['variants']]}")

    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print(f"\n{total} webp files written to {OUT}")


if __name__ == "__main__":
    main()
