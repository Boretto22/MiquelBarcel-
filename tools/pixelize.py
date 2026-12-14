"""Fits a generated illustration onto the real 256x144 pixel grid.

Default: two inks only. Midtones become an ordered dither; deep shadow stays solid black and
highlights stay solid white, so the picture reads as a simplified retro print rather than a photo.

Usage: python tools/pixelize.py SOURCE OUTPUT [--preview 4]
       python tools/pixelize.py SOURCE OUTPUT --color --colors 24
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

W, H = 256, 144
INK = np.array([16, 16, 21], np.uint8)
PAPER = np.array([241, 232, 214], np.uint8)


def block_median(img: Image.Image) -> np.ndarray:
    src = np.asarray(img.convert('RGB').resize((W * 5, H * 5), Image.LANCZOS), dtype=np.float32)
    blocks = src.reshape(H, 5, W, 5, 3).transpose(0, 2, 1, 3, 4).reshape(H, W, 25, 3)
    return np.median(blocks, axis=2)


METHODS = {'maxcoverage': Image.Quantize.MAXCOVERAGE, 'mediancut': Image.Quantize.MEDIANCUT, 'octree': Image.Quantize.FASTOCTREE}


def quantize(rgb: np.ndarray, colors: int, method: str) -> np.ndarray:
    img = Image.fromarray(rgb.clip(0, 255).astype(np.uint8))
    q = img.quantize(colors=colors, method=METHODS[method], kmeans=4, dither=Image.Dither.NONE)
    return np.asarray(q.convert('RGB'))


def despeckle(rgb: np.ndarray, threshold: float = 28.0) -> np.ndarray:
    """A pixel unlike all four neighbours, when three of them agree and the difference is small, is noise."""
    out = rgb.copy()
    lum = rgb.astype(np.float32) @ np.array([.299, .587, .114], dtype=np.float32)
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            here = rgb[y, x]
            around = [rgb[y - 1, x], rgb[y + 1, x], rgb[y, x - 1], rgb[y, x + 1]]
            if any((n == here).all() for n in around):
                continue
            values, counts = np.unique(np.array(around), axis=0, return_counts=True)
            if counts.max() < 3:
                continue
            major = values[counts.argmax()]
            if abs(lum[y, x] - float(major @ np.array([.299, .587, .114]))) < threshold:
                out[y, x] = major
    return out


def framed(img: Image.Image, mode: str) -> Image.Image:
    """'cover' fills the frame; 'contain' keeps the whole picture on a black field."""
    img = img.convert('RGB')
    w, h = img.size
    if mode == 'contain':
        scale = min(W / w, H / h)
        nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
        resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new('RGB', (W, H), tuple(int(v) for v in INK))
        canvas.paste(resized, ((W - nw) // 2, (H - nh) // 2))
        return canvas
    scale = max(W / w, H / h)
    nw, nh = max(W, round(w * scale)), max(H, round(h * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left, top = (nw - W) // 2, (nh - H) // 2
    return resized.crop((left, top, left + W, top + H))


def mono_hard(img: Image.Image) -> np.ndarray:
    """For drawings and pictures that are already black and white: keep the shapes, drop the second dither."""
    lum = block_median(img) @ np.array([.299, .587, .114], np.float32)
    small = lum.reshape(H // 2, 2, W // 2, 2).mean(axis=(1, 3))
    paper = small >= 150
    full = np.repeat(np.repeat(paper, 2, axis=0), 2, axis=1)
    out = np.empty((H, W, 3), np.uint8)
    out[:] = INK
    out[full] = PAPER
    return out


def mono(img: Image.Image) -> np.ndarray:
    """Two inks at a chunky scale. Most of the picture is flat black or flat white;
    dithering only fills the narrow middle band, in 2×2 blocks."""
    lum = block_median(img) @ np.array([.299, .587, .114], np.float32)
    small = lum.reshape(H // 2, 2, W // 2, 2).mean(axis=(1, 3))
    lo, hi = np.percentile(small, (10, 90))
    tone = np.clip((small - lo) / max(1.0, hi - lo), 0, 1)
    h2, w2 = small.shape
    bayer4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32)
    threshold = np.tile((bayer4 + .5) / 16, (h2 // 4 + 1, w2 // 4 + 1))[:h2, :w2]
    paper = np.zeros((h2, w2), bool)
    paper[tone >= .62] = True
    mid = (tone > .28) & (tone < .62)
    paper[mid] = tone[mid] > threshold[mid]
    full = np.repeat(np.repeat(paper, 2, axis=0), 2, axis=1)
    out = np.empty((H, W, 3), np.uint8)
    out[:] = INK
    out[full] = PAPER
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source')
    parser.add_argument('output')
    parser.add_argument('--color', action='store_true', help='limited colour palette instead of black and white dither')
    parser.add_argument('--colors', type=int, default=24)
    parser.add_argument('--method', choices=METHODS, default='mediancut')
    parser.add_argument('--preview', type=int, default=0, help='also write an enlarged copy at this integer scale')
    args = parser.parse_args()

    if args.color:
        rgb = despeckle(quantize(block_median(Image.open(args.source)), args.colors, args.method))
    else:
        rgb = mono(Image.open(args.source))
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgb).save(out, optimize=True)
    if args.preview:
        big = Image.fromarray(rgb).resize((W * args.preview, H * args.preview), Image.NEAREST)
        big.save(out.with_name(out.stem + f'@{args.preview}x.png'))
    print(out, len(np.unique(rgb.reshape(-1, 3), axis=0)), 'colours')


if __name__ == '__main__':
    main()
