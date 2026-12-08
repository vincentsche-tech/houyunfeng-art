#!/usr/bin/env python3
"""Detect the canvas inside each face-on photograph and emit a tight crop.

The plaster wall behind the works is near-white and almost unsaturated, the
paintings are not — so a saturation mask plus row/column energy gives a stable
bounding box without any hand-tuned coordinates.
"""
import json
import os
import sys
from PIL import Image
import numpy as np

SRC = "D:/BaiduNetdiskDownload/资料素材/在售作品照片"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "img", "works")


def bbox_of_canvas(path):
    im = Image.open(path)
    im = im.convert("RGB")
    w0, h0 = im.size
    small = im.resize((800, round(800 * h0 / w0)), Image.BILINEAR)
    hsv = np.asarray(small.convert("HSV")).astype(np.int16)
    sat, val = hsv[:, :, 1], hsv[:, :, 2]

    # canvas: some colour, not the shadow, not the dark frame edge
    mask = (sat > 34) & (val > 55)

    # energy per row / column; a 1px speck cannot pass
    rs = mask.sum(axis=1)
    cs = mask.sum(axis=0)
    thr_r = max(6, int(rs.max() * 0.18))
    thr_c = max(6, int(cs.max() * 0.18))

    rows = np.where(rs > thr_r)[0]
    cols = np.where(cs > thr_c)[0]
    if len(rows) < 2 or len(cols) < 2:
        return None

    top, bot = int(rows[0]), int(rows[-1])
    left, right = int(cols[0]), int(cols[-1])

    sx = w0 / small.width
    sy = h0 / small.height
    box = [left * sx, top * sy, (right + 1) * sx, (bot + 1) * sy]

    # the canvas is rectangular: nudge to the detected aspect, centred, so a
    # few stray leaves at the edge cannot skew the result
    bw, bh = box[2] - box[0], box[3] - box[1]
    return [round(v) for v in box], (round(bw), round(bh))


def hero_crop(wid, fname, widths=(1400, 900), ratio=0.74, zoom=1.62):
    """Frame the painting inside its room: enough wall to read the scale, not enough to drown it."""
    path = os.path.join(SRC, wid, fname)
    res = bbox_of_canvas(path)
    if not res:
        return None
    box, _ = res
    bx, by = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    bh = box[3] - box[1]

    im = Image.open(path)
    im = im.convert("RGB") if im.mode != "RGB" else im

    fh = min(bh * zoom, im.height)
    fw = fh * ratio
    if fw > im.width:
        fw = im.width
        fh = fw / ratio

    left = max(0, min(im.width - fw, bx - fw / 2))
    top = max(0, min(im.height - fh, by - fh * 0.52))
    crop = im.crop((round(left), round(top), round(left + fw), round(top + fh)))

    for w in widths:
        r = crop if crop.width <= w else crop.resize((w, round(crop.height * w / crop.width)), Image.LANCZOS)
        r.save(os.path.join(OUT, f"{wid}-hero-{w}.webp"), "WEBP", quality=80, method=6)
    print(f"hero {wid}: {crop.size}")
    return crop


def main():
    picks = json.load(open(os.path.join(ROOT, "assets", "img", "manifest.json"), encoding="utf-8"))
    report = {}
    for wid in [f"{i:03d}" for i in range(1, 8)]:
        fname = picks[wid]["face"]["source"]
        path = os.path.join(SRC, wid, fname)
        res = bbox_of_canvas(path)
        if not res:
            print(f"{wid}: NO BBOX", file=sys.stderr)
            continue
        box, _ = res
        im = Image.open(path)
        im = im.convert("RGB") if im.mode != "RGB" else im
        crop = im.crop((box[0], box[1], box[2], box[3]))
        report[wid] = {"box": box, "size": crop.size, "src": fname}
        print(f"{wid} box={box} -> {crop.size}  ratio {crop.width/crop.height:.3f}")

        for w in (1600, 900, 480):
            r = crop if crop.width <= w else crop.resize((w, round(crop.height * w / crop.width)), Image.LANCZOS)
            r.save(os.path.join(OUT, f"{wid}-crop-{w}.webp"), "WEBP", quality=80, method=6)

    json.dump(report, open(os.path.join(ROOT, "assets", "img", "crops.json"), "w"), indent=1)

    hero_crop("001", picks["001"]["wall"]["source"])
    # verification strip
    cells = []
    for wid, meta in report.items():
        f = os.path.join(OUT, f"{wid}-crop-900.webp")
        if os.path.exists(f):
            cells.append((wid, Image.open(f).convert("RGB")))
    cw, ch = 260, 340
    sheet = Image.new("RGB", (cw * len(cells), ch), "white")
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    for i, (wid, im) in enumerate(cells):
        im.thumbnail((cw - 10, ch - 26))
        sheet.paste(im, (i * cw + 5, 22))
        d.text((i * cw + 6, 5), wid, fill=(180, 0, 0))
    sheet.save(os.path.join(ROOT, "tmp_crop_check.jpg"), quality=85)
    print("check -> tmp_crop_check.jpg")


if __name__ == "__main__":
    main()
