"""Places the six photos from 14 Dec into the scenes, in the two-ink print.

Covers stay whole (contain). The workshop is cropped out of the book page so the
studio itself fills the frame. The concert keeps more of the photograph, so the
crowd is not a flat silhouette.
"""
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SHOTS = Path(r'C:\Users\mirot\.cursor\projects\c-Users-mirot-OneDrive-Desktop-Inform-tica-MiquelBarcel\assets')
REF = ROOT / 'references' / 'visual'
SCENES = ROOT / 'public' / 'assets' / 'scenes'
W, H = 256, 144
INK = np.array([16, 16, 21], np.uint8)
PAPER = np.array([241, 232, 214], np.uint8)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + .5) / 16

SRC = {
    'cercle': SHOTS / 'Captura_de_pantalla_2026-12-14_183936-d1045cdf-a314-45d0-8835-f98ce51933dc.png',
    'diaris': SHOTS / 'Captura_de_pantalla_2026-12-14_183956-bb1b1699-919c-41cb-a6cc-aab092926b53.png',
    'entrevista': SHOTS / 'Captura_de_pantalla_2026-12-14_184002-ad21e432-3d41-424a-8fb5-80e67018a857.png',
    'vida': SHOTS / 'Captura_de_pantalla_2026-12-14_184007-f6f2201d-d3af-45cd-934b-8966244aed81.png',
    'grafiti': SHOTS / 'Captura_de_pantalla_2026-12-14_184018-35111889-dec9-4b8d-b20a-9839c3698de2.png',
    'lluis': SHOTS / 'Captura_de_pantalla_2026-12-14_184025-fc3cbdaf-b302-45f2-895e-b3431d77d4b0.png',
}


def luma(im: Image.Image) -> np.ndarray:
    return np.asarray(im.convert('RGB'), np.float32) @ np.array([.299, .587, .114], np.float32)


def content_box(im: Image.Image, below: float) -> Image.Image:
    g = luma(im)
    ys, xs = np.where(g < below)
    if len(xs) == 0:
        return im
    return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def fit(im: Image.Image, w: int, h: int, mode: str) -> Image.Image:
    im = im.convert('RGB')
    sw, sh = im.size
    scale = min(w / sw, h / sh) if mode == 'contain' else max(w / sw, h / sh)
    nw, nh = max(1, round(sw * scale)), max(1, round(sh * scale))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    if mode == 'contain':
        canvas = Image.new('RGB', (w, h), tuple(int(v) for v in INK))
        canvas.paste(resized, ((w - nw) // 2, (h - nh) // 2))
        return canvas
    left, top = max(0, (nw - w) // 2), max(0, (nh - h) // 2)
    return resized.crop((left, top, left + w, top + h))


def stretch(im: Image.Image) -> Image.Image:
    """Pull the photograph's own blacks and whites apart before the print."""
    g = luma(im)
    lo, hi = np.percentile(g, (5, 95))
    tone = np.clip((g - lo) / max(1.0, hi - lo), 0, 1)
    rgb = np.asarray(im.convert('RGB'), np.float32)
    # Recolour by the stretched luminance so a white shirt stays white.
    gray = (tone * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([gray, gray, gray]))


def ink_paper(paper: np.ndarray) -> Image.Image:
    out = np.empty((H, W, 3), np.uint8)
    out[:] = INK
    out[paper] = PAPER
    return Image.fromarray(out)


def stroke_cover(im: Image.Image) -> Image.Image:
    """Threshold first, then keep any black stroke. Thin title letters survive the shrink."""
    g = luma(im)
    sh, sw = g.shape
    nh, nw = H, max(1, round(sw * H / sh))
    ink = g < 150
    ys = np.linspace(0, sh, nh + 1).astype(int)
    xs = np.linspace(0, sw, nw + 1).astype(int)
    paper = np.ones((nh, nw), bool)
    for y in range(nh):
        for x in range(nw):
            paper[y, x] = not ink[ys[y]:ys[y + 1], xs[x]:xs[x + 1]].any()
    rgb = np.empty((H, W, 3), np.uint8)
    rgb[:] = INK
    block = np.empty((nh, nw, 3), np.uint8)
    block[:] = INK
    block[paper] = PAPER
    x0 = (W - nw) // 2
    rgb[:, x0:x0 + nw] = block
    return Image.fromarray(rgb)


def hard_cut(im: Image.Image, cut: float) -> Image.Image:
    return ink_paper(luma(im) >= cut)


def fine(im: Image.Image, dark: float, light: float) -> Image.Image:
    """Per-pixel print. Used for covers, where a 2×2 block would erase the title."""
    g = luma(im)
    yy, xx = np.indices(g.shape)
    thresh = dark + (light - dark) * BAYER[yy % 4, xx % 4]
    paper = g >= light
    mid = (g > dark) & (g < light)
    paper = paper | (mid & (g >= thresh))
    out = np.empty((H, W, 3), np.uint8)
    out[:] = INK
    out[paper] = PAPER
    return Image.fromarray(out)


def retro(im: Image.Image, dark: float, light: float) -> Image.Image:
    """Solid ink, solid paper, and a 2×2 dither only in between."""
    g = luma(im)
    h2, w2 = H // 2, W // 2
    small = g[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2).mean(axis=(1, 3))
    tone = np.clip((small - dark) / max(1.0, light - dark), 0, 1)
    thresh = np.tile(BAYER, (h2 // 4 + 1, w2 // 4 + 1))[:h2, :w2]
    paper = np.zeros((h2, w2), bool)
    paper[small >= light] = True
    mid = (small > dark) & (small < light)
    paper[mid] = tone[mid] > thresh[mid]
    full = np.repeat(np.repeat(paper, 2, axis=0), 2, axis=1)
    out = np.empty((H, W, 3), np.uint8)
    out[:] = INK
    out[full] = PAPER
    return Image.fromarray(out)


def save(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, optimize=True)
    big = im.resize((W * 3, H * 3), Image.NEAREST)
    preview = ROOT / 'references' / 'screenshots' / f'{path.stem}-nou.png'
    # Keep previews named by the scene folder so they do not overwrite each other.
    preview = ROOT / 'references' / 'screenshots' / f'{path.parent.name}-{path.stem}.png'
    big.save(preview)


def instagram_photo(im: Image.Image) -> Image.Image:
    """Drop the Instagram header and buttons. Keep the whole framed photograph."""
    return im.crop((50, 42, 237, 271))


def phone(face: Image.Image) -> Image.Image:
    body = Image.new('RGB', (W, H), tuple(int(v) for v in INK))
    draw = ImageDraw.Draw(body)
    x0, y0, x1, y1 = 74, 4, 182, 140
    paper = tuple(int(v) for v in PAPER)
    ink = tuple(int(v) for v in INK)
    draw.rounded_rectangle((x0, y0, x1, y1), radius=8, fill=paper)
    draw.rounded_rectangle((x0 + 5, y0 + 8, x1 - 5, y1 - 8), radius=3, fill=ink)
    sx, sy, sw, sh = x0 + 8, y0 + 12, (x1 - 5) - (x0 + 8) - 3, (y1 - 8) - (y0 + 12) - 4
    screen = fit(face, sw, sh, 'cover')
    screen = retro(screen.resize((W, H), Image.NEAREST), 48, 200).resize((sw, sh), Image.NEAREST)
    body.paste(screen, (sx, sy))
    draw.rectangle((x0 + 38, y1 - 6, x1 - 38, y1 - 4), fill=ink)
    return body


def main() -> None:
    REF.mkdir(parents=True, exist_ok=True)
    names = {
        'cercle': 'portada-el-cercle-de-felanitx-sencera.png',
        'diaris': 'reportatge-samuel-aranda.png',
        'entrevista': 'entrevista-taller-tusquets.png',
        'vida': 'portada-de-la-meva-vida-sencera.png',
        'grafiti': 'grafiti-mur.png',
        'lluis': 'lluis-vecina.png',
    }
    for key, name in names.items():
        shutil.copyfile(SRC[key], REF / name)

    cercle = stroke_cover(Image.open(SRC['cercle']))
    save(cercle, SCENES / '07-felanitx-manacor' / 'background.png')

    papers = fit(instagram_photo(Image.open(SRC['diaris'])), W, H, 'contain')
    rgb = np.asarray(papers.convert('RGB'), np.float32)
    marked = luma(papers) - (rgb.max(axis=2) - rgb.min(axis=2)) * 0.9
    save(ink_paper(marked >= 120), SCENES / '08-el-pais-samuel-aranda' / 'diaris.png')

    fitted = fit(Image.open(SRC['entrevista']), W, H, 'cover')
    tones = luma(fitted)
    lo, hi = np.percentile(tones, (8, 92))
    stretched = np.clip((tones - lo) / max(1.0, hi - lo), 0, 1) * 255
    entrevista = ink_paper(stretched >= 140)
    for dest in (
        SCENES / '10-documental' / 'damia.png',
        SCENES / '10-documental' / 'background.png',
        SCENES / '11-televisor' / 'background.png',
    ):
        save(entrevista, dest)

    vida = fine(fit(Image.open(SRC['vida']), W, H, 'contain'), 55, 145)
    save(vida, SCENES / '13-xisco-llibre' / 'porta.png')
    save(vida, SCENES / '13-xisco-llibre' / 'portada.png')

    book = Image.open(ROOT / 'references' / 'visual' / '08_foto_taller_llibre.png')
    studio = content_box(book, 210)
    taller = hard_cut(fit(studio, W, H, 'cover'), 140)
    save(taller, SCENES / '13-xisco-llibre' / 'taller.png')

    grafiti = retro(fit(Image.open(SRC['grafiti']), W, H, 'contain'), 60, 185)
    save(grafiti, SCENES / '14-grafiti' / 'background.png')

    concert = Image.open(ROOT / 'references' / 'visual' / '09_public_concert.jpg')
    save(retro(fit(concert, W, H, 'cover'), 30, 215), SCENES / '15-concert' / 'background.png')

    save(phone(Image.open(SRC['lluis'])), SCENES / '16-mobil-camiseta' / 'mobil.png')

    end = Image.new('RGB', (W, H), tuple(int(v) for v in INK))
    save(end, SCENES / '18-fi' / 'background.png')

    story_path = ROOT / 'public' / 'data' / 'story.ca.json'
    story = json.loads(story_path.read_text(encoding='utf-8'))
    for scene in story['scenes']:
        if scene['id'] == '01-proleg':
            parts = [f['text'] for f in scene['narrativeFragments']]
            scene['narrativeFragments'] = [{'text': ' '.join(parts)}]
        for fragment in scene['narrativeFragments']:
            fragment['text'] = fragment['text'].replace(
                'com El cercle de Felanitx', 'com «El cercle de Felanitx»')
            if fragment['text'].startswith('promocionada en un reportatge'):
                fragment['shot'] = 'diaris'
    if not any(s['id'] == '18-fi' for s in story['scenes']):
        story['scenes'].append({
            'id': '18-fi',
            'title': 'Fi',
            'sourcePage': 9,
            'status': 'ready',
            'shots': ['fi'],
            'visualAssets': [{
                'id': 'fi',
                'file': 'assets/scenes/18-fi/background.png',
                'layer': 0,
                'status': 'final',
                'shot': 'fi',
            }],
            'narrativeFragments': [{'text': 'Fi'}],
            'animationCues': [],
            'audioCues': [],
            'transitionIn': {'type': 'fade'},
            'transitionOut': {'type': 'fade'},
        })
    story_path.write_text(json.dumps(story, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('scenes', len(story['scenes']))


if __name__ == '__main__':
    main()
