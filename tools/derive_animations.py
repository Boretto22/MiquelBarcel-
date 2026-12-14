"""One-bit animation strips taken from the dithered pictures themselves.

A lit window is a black opening filled with the paper ink, then emptied again.
A glint is a 2×2 of paper that appears on a dark spot of the table.

Usage: python tools/derive_animations.py
"""
import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCENES = ROOT / 'public' / 'assets' / 'scenes'
PAPER = np.array([241, 232, 214], np.uint8)


def load(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert('RGB'))


def paper_mask(rgb: np.ndarray) -> np.ndarray:
    return rgb[..., 0] > 200


def components(mask: np.ndarray):
    seen = np.zeros(mask.shape, bool)
    height, width = mask.shape
    found = []
    for y in range(height):
        for x in range(width):
            if not mask[y, x] or seen[y, x]:
                continue
            queue = deque([(y, x)])
            seen[y, x] = True
            points = []
            while queue:
                cy, cx = queue.popleft()
                points.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < height and 0 <= nx < width and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        queue.append((ny, nx))
            found.append(points)
    return found


def save_strip(frames: list[np.ndarray], path: Path):
    Image.fromarray(np.concatenate(frames, axis=1), 'RGBA').save(path, optimize=True)


def blank(h: int, w: int) -> np.ndarray:
    return np.zeros((h, w, 4), np.uint8)


def les_corts():
    rgb = load(SCENES / '12-les-corts' / 'background.png')
    ink = ~paper_mask(rgb)
    choice = None
    for points in components(ink):
        ys = [p[0] for p in points]
        xs = [p[1] for p in points]
        top, bottom, left, right = min(ys), max(ys), min(xs), max(xs)
        height, width = bottom - top + 1, right - left + 1
        if not (24 <= top and bottom <= 100 and 70 <= left and right <= 190):
            continue
        if not (10 <= len(points) <= 48 and 4 <= height <= 16 and 4 <= width <= 14):
            continue
        # An opening: paper around it, not a crack in the dither.
        ring = ink[max(0, top - 2):bottom + 3, max(0, left - 2):right + 3]
        if ring.mean() > .55:
            continue
        if choice is None or abs(width - height) < choice[0]:
            choice = (abs(width - height), points, top, left, height, width)
    if choice is None:
        raise SystemExit('Cap finestra fosca prou neta per animar.')
    _, points, top, left, height, width = choice
    on = blank(height, width)
    for y, x in points:
        on[y - top, x - left, :3] = PAPER
        on[y - top, x - left, 3] = 255
    off = blank(height, width)
    frames = [on] * 8 + [off] * 8
    save_strip(frames, SCENES / '12-les-corts' / 'finestres.png')
    return {'x': left, 'y': top, 'frames': 16, 'frameWidth': width, 'fps': 4}


def bar():
    rgb = load(SCENES / '09-bar' / 'pla-mitja' / 'background.png')
    dark = ~paper_mask(rgb)
    spot = None
    for y in range(86, 102):
        for x in range(100, 150):
            if dark[y:y + 2, x:x + 2].all() and paper_mask(rgb)[y - 1:y + 3, x - 1:x + 3].sum() >= 4:
                spot = (x, y)
                break
        if spot:
            break
    if spot is None:
        spot = (120, 92)
    x, y = spot
    on = blank(2, 2)
    on[..., :3] = PAPER
    on[..., 3] = 255
    frames = [blank(2, 2)] * 3 + [on] * 2 + [blank(2, 2)] * 3
    save_strip(frames, SCENES / '09-bar' / 'pla-mitja' / 'reflexos.png')
    return {'x': x, 'y': y, 'frames': 8, 'frameWidth': 2, 'fps': 4}


if __name__ == '__main__':
    print(json.dumps({'corts-finestres': les_corts(), 'bar-reflexos': bar()}, indent=2))
