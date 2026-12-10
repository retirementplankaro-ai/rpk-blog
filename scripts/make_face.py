"""Turn the owner's photos into thumbnail cut-outs.

Usage:  python3 scripts/make_face.py photo1.jpg [photo2.jpg ...]
Writes assets/brand/faces/face_<n>.png (person only, transparent background,
white sticker outline, cropped to the person). thumbs.py then puts one of
them, rotating, big at the bottom of every cover, like the top Reels in this niche.
Best photos: waist up, looking at the camera, plain background, good light;
different expressions (pointing, thinking with hand on chin, surprised, smiling).
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/brand/faces"


def cutout(path):
    import mediapipe as mp
    img = Image.open(path).convert("RGB")
    img.thumbnail((1600, 1600))
    arr = np.array(img)
    with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0) as seg:
        mask = seg.process(arr).segmentation_mask
    m = Image.fromarray((np.clip((mask - 0.35) / 0.3, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
    rgba = img.convert("RGBA"); rgba.putalpha(m)
    bbox = m.point(lambda v: 255 if v > 40 else 0).getbbox()
    rgba = rgba.crop(bbox)
    # white sticker outline
    a = rgba.split()[3]
    ring = a.filter(ImageFilter.MaxFilter(17))
    out = Image.new("RGBA", rgba.size, (255, 255, 255, 0))
    out.putalpha(ring)
    out = Image.composite(Image.new("RGBA", rgba.size, (255, 255, 255, 255)), out, ring)
    out.alpha_composite(rgba)
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    n = len(list(OUT.glob("face_*.png")))
    for p in sys.argv[1:]:
        n += 1
        f = OUT / f"face_{n}.png"
        cutout(p).save(f)
        print(f)
