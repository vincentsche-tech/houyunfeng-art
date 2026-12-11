"""Crop, grade and export the group photograph for the lineage page.

The same grading the inscription shot got, so the two photographs sit together
on the site without one looking like a phone snap: warm tungsten cast pulled
back toward the paper tone, saturation eased down, contrast eased down.
"""
import numpy as np
from PIL import Image, ImageEnhance
import os

SRC = r'D:/workbuddy-出海web/tmp/p1_clean.png'
OUT = r'D:/workbuddy-出海web/houyunfeng-art/assets/img/studio'

# 4:5 window on the 2568x3428 original: right side trimmed to drop the palette
# trolley and boxes, bottom to the shins, top just below the ceiling beam
X0, X1 = 0, 2054
Y0, Y1 = 342, 2910


def grade(img):
    a = np.asarray(img).astype(np.float32)
    a[..., 0] *= 0.975      # take down the tungsten yellow
    a[..., 1] *= 0.996
    a[..., 2] *= 1.022
    a *= 1.045
    np.clip(a, 0, 255, out=a)
    out = Image.fromarray(a.astype(np.uint8))
    out = ImageEnhance.Color(out).enhance(0.86)
    out = ImageEnhance.Contrast(out).enhance(0.95)
    return out


if __name__ == '__main__':
    im = Image.open(SRC).convert('RGB')
    c = im.crop((X0, Y0, X1, Y1))
    print('crop', c.size, 'ratio', round(c.size[0] / c.size[1], 4))
    c = grade(c)

    os.makedirs(OUT, exist_ok=True)
    for w in (1440, 720):
        h = round(w * c.size[1] / c.size[0])
        p = os.path.join(OUT, f'maoxuhui-hou-{w}.webp')
        c.resize((w, h), Image.LANCZOS).save(p, 'WEBP', quality=84, method=6)
        print(p, f'{w}x{h}', round(os.path.getsize(p) / 1024, 1), 'KB')

    c.resize((760, round(760 * c.size[1] / c.size[0])), Image.LANCZOS).save(
        r'D:/workbuddy-出海web/tmp/p1_final_preview.jpg', quality=90)
    print('preview written')
