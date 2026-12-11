"""Remove the vertical wooden batten hanging on the white studio wall.

Measured on the 2568x3428 original: x 995-1104, y 201-711, its foot running
behind the sitter's hair.

Two approaches failed first and their failures are instructive:

1. Colour-thresholded mask -- the batten's middle section is in shade and
   drifted out of the saturation window, leaving a brown hole that inpainting
   then preserved perfectly.
2. Cloning real wall grain from a nearby strip -- the JPEG's 8x8 DCT blocks
   came with it and the high-pass turned them into visible horizontal banding.

So: a measured rectangle for the mask, and synthetic grain matched to the
wall's own high-frequency deviation for the texture. Wall colour is
interpolated between the strips hugging each side, and a per-row seam
correction forces the patch to meet the wall exactly at both edges. The mask
fades out at the bottom so it does not eat into the hair.
"""
import numpy as np
from PIL import Image
import cv2
from scipy.ndimage import gaussian_filter1d, gaussian_filter

SRC = r'D:/BaiduNetdiskDownload/资料素材/微信图片_20261211080308_245_2.jpg'
OUT = r'D:/workbuddy-出海web/tmp/p1_clean.png'   # intermediate, fed to make_lineage_photo.py

X0, X1 = 987, 1104      # batten, plus the bright edge along its left side
Y0, Y1 = 202, 712       # top starts just below the beam's shadow line
FADE_TOP, FADE_BOT = 4, 6
SIDE = 20               # wall sampling width
SMOOTH_Y = 26           # smooth the per-row wall medians
FEATHER = 7


def build_mask(h, w):
    """Rectangle mask with a slanted bottom that follows the hairline.

    The sitter's hair rises from y 712 at the right edge of the patch to y 681
    at the left, so a flat bottom cut would erase 30px of hair on one side.
    """
    mask = np.zeros((h, w), np.float32)
    xs = np.arange(X0, X1)
    ybot = (675 + (xs - X0) * (712 - 675) / (X1 - X0 - 1)).astype(int)
    for i, x in enumerate(xs):
        mask[Y0:ybot[i], x] = 1.0
        for k in range(FADE_BOT):
            y = ybot[i] - 1 - k
            if 0 <= y < h:
                mask[y, x] = (k + 1) / (FADE_BOT + 1)
    for i in range(FADE_TOP):
        mask[Y0 + i, X0:X1] = (i + 1) / (FADE_TOP + 1)
    return cv2.GaussianBlur(mask, (0, 0), FEATHER)


def fill(a, mask):
    h, w, _ = a.shape
    H, W = Y1 - Y0, X1 - X0

    # sample a few pixels clear of the edge: the pixel immediately beside the
    # batten carries a specular rim that would drag the whole patch brighter
    left = np.median(a[:, X0 - SIDE:X0 - 8], axis=1)
    right = np.median(a[:, X1 + 8:X1 + SIDE], axis=1)
    left = gaussian_filter1d(left, SMOOTH_Y, axis=0)
    right = gaussian_filter1d(right, SMOOTH_Y, axis=0)
    t = (np.arange(W) / (W - 1))[:, None]
    grad = left[Y0:Y1, None, :] * (1 - t)[None] + right[Y0:Y1, None, :] * t[None]

    # low frequency: not a left-to-right interpolation. The wall's shading is
    # not linear across the patch -- it is a 2D falloff. A normalised
    # convolution with the patch masked out lets the surrounding wall bleed in
    # and estimates that surface directly, which linear interpolation cannot.
    m = np.ones(a.shape[:2], np.float32)
    m[Y0:Y1, X0:X1] = 0.0
    # only sample actual wall: the sitter's hair sits directly below the patch
    # and would otherwise darken its lower half through the convolution
    m *= (a.mean(axis=2) > 175).astype(np.float32)
    num = cv2.GaussianBlur(a * m[:, :, None], (0, 0), 45)
    den = cv2.GaussianBlur(m, (0, 0), 45)
    low = num / np.maximum(den, 1e-4)[:, :, None]
    low = low[Y0:Y1, X0:X1]

    # grain: real wall texture from a clean strip on the right, resized to the
    # patch height, with its own low frequency removed so only texture survives
    dy0, dy1 = Y0, 680                      # strip ends above the sitter's hair
    donor = a[dy0:dy1, X1 + 8:X1 + 8 + W]
    donor = cv2.resize(donor, (W, H), interpolation=cv2.INTER_CUBIC)
    dlow = cv2.GaussianBlur(donor, (0, 0), 34)
    tex = donor - dlow
    tex = tex - tex.mean(axis=1, keepdims=True)
    tex = tex - tex.mean()                  # global level must not drift

    body = low + tex * 1.15

    # seam correction: force the patch to meet the wall pixel-for-pixel at both
    # edges, then carry that offset across so nothing steps. The offsets are
    # smoothed along y -- taken raw they carry the wall's per-row noise, and
    # adding that straight into the patch reintroduces the banding.
    eL = np.median(a[Y0:Y1, X0 - 8:X0 - 3], axis=1) - body[:, 0]
    eR = np.median(a[Y0:Y1, X1 + 3:X1 + 8], axis=1) - body[:, W - 1]
    eL = gaussian_filter1d(eL, 22, axis=0)
    eR = gaussian_filter1d(eR, 22, axis=0)
    bias = eL[:, None, :] * (1 - t)[None] + eR[:, None, :] * t[None]
    body = body + bias

    filled = a.copy()
    filled[Y0:Y1, X0:X1] = body
    m3 = mask[:, :, None]
    return a * (1 - m3) + filled * m3


if __name__ == '__main__':
    np.random.seed(11)
    im = Image.open(SRC).convert('RGB')
    a = np.asarray(im).astype(np.float32)
    mask = build_mask(*a.shape[:2])
    out = fill(a, mask)

    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    img.save(OUT)
    print('wrote', OUT)

    img.crop((900, 140, 1200, 760)).resize((600, 1240),
                                            Image.LANCZOS).save(
        r'D:/workbuddy-出海web/tmp/chk_v5.png')
    img.resize((720, int(720 * img.size[1] / img.size[0])),
               Image.LANCZOS).save(
        r'D:/workbuddy-出海web/tmp/p1_clean_full.jpg', quality=92)
    print('proofs written')
