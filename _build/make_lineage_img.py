#!/usr/bin/env python3
"""Build the Lineage photograph (Mao Xuhui inscribing a monograph, Kunming 2026).

Source: D:/BaiduNetdiskDownload/资料素材/微信图片_20261211080317_246_2.jpg
Output: assets/img/studio/maoxuhui-1440.webp + -720.webp  (4:5 crop)

The source is a phone photograph taken indoors under warm artificial light. The
crop removes the top shelf clutter and the floor; the colour pass pulls the warm
cast toward neutral so it sits with the site's paper tone (#f7f4ee) without
looking filtered, and drops saturation slightly to keep the photograph reading as
a record rather than a colour image.
"""
import os
from PIL import Image, ImageEnhance
import numpy as np

SRC = "D:/BaiduNetdiskDownload/资料素材/微信图片_20261211080317_246_2.jpg"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "img", "studio")

# crop window as fractions of the original (3526 x 4704)
# Tighter than a full-height crop: at the width this is shown on the page a
# full-height frame pushes both faces down to ~60 px, which loses the one thing
# the photograph is there to show.
TOP, BOTTOM = 0.075, 0.875
ASPECT = 0.8  # 4:5 portrait


def process():
    im = Image.open(SRC).convert("RGB")
    w, h = im.size
    ch = int(h * (BOTTOM - TOP))
    cw = int(ch * ASPECT)
    x0 = (w - cw) // 2
    y0 = int(h * TOP)
    c = im.crop((x0, y0, x0 + cw, y0 + ch))

    a = np.asarray(c).astype(np.float32)
    a[..., 0] *= 0.975   # pull red  -> removes the tungsten-yellow cast
    a[..., 1] *= 0.996
    a[..., 2] *= 1.022   # push blue -> brings the whites back to neutral
    a *= 1.045           # lift exposure across the frame
    np.clip(a, 0, 255, out=a)
    c = Image.fromarray(a.astype(np.uint8))
    c = ImageEnhance.Color(c).enhance(0.86)      # -14% saturation
    c = ImageEnhance.Contrast(c).enhance(0.95)   # -5% contrast
    return c


def main():
    os.makedirs(OUT, exist_ok=True)
    img = process()
    # The inscription is the reason this photograph exists, so the large size
    # keeps enough quality to read the pen strokes; the small size is only ever
    # shown at ~360 px wide on phones.
    for target_w, q in ((1440, 80), (720, 86)):
        target_h = round(target_w / ASPECT)
        out = img.resize((target_w, target_h), Image.LANCZOS)
        path = os.path.join(OUT, f"maoxuhui-{target_w}.webp")
        out.save(path, "WEBP", quality=q, method=6)
        print(f"{path}  {target_w}x{target_h}  q{q}  {os.path.getsize(path)/1024:.1f} KB")


if __name__ == "__main__":
    main()
