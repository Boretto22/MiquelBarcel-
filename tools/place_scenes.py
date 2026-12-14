"""Places every reference and the missing scenes onto the 256×144 grid, in the same two inks."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pixelize import INK, PAPER, W, H, framed, mono

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'references'
GEN = Path(r'C:\Users\mirot\.cursor\projects\c-Users-mirot-OneDrive-Desktop-Inform-tica-MiquelBarcel\assets')
SCENES = ROOT / 'public' / 'assets' / 'scenes'
INK_T = tuple(int(v) for v in INK)
PAPER_T = tuple(int(v) for v in PAPER)


def save(img: Image.Image, path: Path, mode: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(mono(framed(img, mode))).save(path, optimize=True)
    print(path.relative_to(ROOT))


def flat(draw_at) -> Image.Image:
    """A picture already made of the two inks. Doubled so the dots match the other scenes."""
    small = Image.new('RGB', (W // 2, H // 2), INK_T)
    draw_at(ImageDraw.Draw(small))
    return small.resize((W, H), Image.Resampling.NEAREST)


def cover():
    def draw(d: ImageDraw.ImageDraw):
        d.rectangle((18, 40, 110, 68), outline=PAPER_T)
        d.line((28, 46, 96, 46), fill=PAPER_T)
        d.line((28, 52, 78, 52), fill=PAPER_T)
        d.line((28, 58, 88, 58), fill=PAPER_T)
        # A lifted corner, the paper motif of the piece.
        d.polygon([(96, 40), (110, 40), (110, 54)], outline=PAPER_T)
    out = SCENES / '00-portada' / 'background.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    flat(draw).save(out, optimize=True)
    print(out.relative_to(ROOT))


def prologue():
    def draw(d: ImageDraw.ImageDraw):
        for x, y in ((4, 6), (8, 20), (120, 10), (14, 60), (110, 64), (60, 4)):
            d.point((x, y), fill=PAPER_T)
            d.point((x + 2, y + 1), fill=PAPER_T)
    out = SCENES / '01-proleg' / 'background.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    flat(draw).save(out, optimize=True)
    print(out.relative_to(ROOT))


def television():
    room = Image.new('RGB', (W, H), INK_T)
    screen = Image.fromarray(mono(framed(Image.open(REF / 'visual' / '07_documental_captura.png'), 'cover')))
    screen = screen.resize((148, 84), Image.Resampling.NEAREST)
    room.paste(screen, (54, 22))
    d = ImageDraw.Draw(room)
    d.rectangle((48, 16, 206, 112), outline=PAPER_T, width=2)
    d.rectangle((118, 112, 138, 128), fill=PAPER_T)
    d.line((96, 128, 160, 128), fill=PAPER_T, width=2)
    # The set throws a little light onto the dark below it.
    for x in range(70, 186, 4):
        d.point((x, 132), fill=PAPER_T)
    out = SCENES / '11-televisor' / 'background.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    room.save(out, optimize=True)
    print(out.relative_to(ROOT))


def phone():
    room = Image.new('RGB', (W, H), INK_T)
    face = Image.fromarray(mono(framed(Image.open(REF / 'characters' / '09_lluis_vecina_foto_probable.png'), 'cover')))
    face = face.resize((64, 96), Image.Resampling.NEAREST)
    room.paste(face, (96, 20))
    d = ImageDraw.Draw(room)
    d.rectangle((90, 12, 166, 124), outline=PAPER_T, width=2)
    d.point((128, 128), fill=PAPER_T)
    out = SCENES / '16-mobil-camiseta' / 'mobil.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    room.save(out, optimize=True)
    print(out.relative_to(ROOT))


def main():
    cover()
    prologue()
    jobs = [
        (REF / 'sketches' / '03_ciclista_esboc.png', SCENES / '02-bicicleta' / 'background.png', 'cover'),
        (GEN / '03-possessio.jpg', SCENES / '03-possessio' / 'background.png', 'cover'),
        (GEN / '04-carta.jpg', SCENES / '04-carta-i-vent' / 'background.png', 'cover'),
        (GEN / '05-sagrada.jpg', SCENES / '05-sagrada-familia' / 'background.png', 'cover'),
        (GEN / '06-mapa.jpg', SCENES / '06-barcelona' / 'background.png', 'cover'),
        (REF / 'visual' / '05_portada_el_cercle_de_felanitx.png', SCENES / '07-felanitx-manacor' / 'background.png', 'contain'),
        (REF / 'visual' / '06_samuel_aranda_instagram_diaris.png', SCENES / '08-el-pais-samuel-aranda' / 'diaris.png', 'cover'),
        (REF / 'visual' / '06_retrat_i_diari_intervingut.png', SCENES / '08-el-pais-samuel-aranda' / 'retrat.png', 'cover'),
        (GEN / 'bar-pla-mitja-samuel-assegut.jpg', SCENES / '09-bar' / 'amb-samuel' / 'background.png', 'cover'),
        (REF / 'visual' / '07_documental_captura.png', SCENES / '10-documental' / 'background.png', 'cover'),
        (REF / 'visual' / '08_portada_de_la_meva_vida.png', SCENES / '13-xisco-llibre' / 'portada.png', 'contain'),
        (REF / 'visual' / '08_foto_taller_llibre.png', SCENES / '13-xisco-llibre' / 'taller.png', 'cover'),
        (REF / 'visual' / '08_grafiti_amic_xisco.png', SCENES / '14-grafiti' / 'background.png', 'cover'),
        (REF / 'visual' / '09_public_concert.jpg', SCENES / '15-concert' / 'background.png', 'cover'),
        (REF / 'visual' / '09_dibuix_camiseta.png', SCENES / '16-mobil-camiseta' / 'camiseta.png', 'contain'),
    ]
    for source, dest, mode in jobs:
        save(Image.open(source), dest, mode)
    television()
    phone()


if __name__ == '__main__':
    main()
