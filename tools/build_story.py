"""Builds story.ca.json from the creator's script, word for word.

Long TEXT blocks are split only at a sentence or a comma, so each piece fits the
three-line box. Joining the pieces with a space restores the original wording.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pixelize import INK, PAPER, W, H, framed, mono

ROOT = Path(__file__).resolve().parents[1]
SCENES = ROOT / 'public' / 'assets' / 'scenes'
REF = ROOT / 'references'
INK_T = tuple(int(v) for v in INK)
PAPER_T = tuple(int(v) for v in PAPER)
# Three full lines, measured in the real text box (Pixelify Sans, letter-spacing included).
LIMIT = 146

# The wording below is the creator's. Nothing in it is rewritten.
TEXTS = {
    '01.1': 'Aquest text, per molt que el tema central sigui Miquel Barceló, no és exactament sobre ell. És més bé un entramat de relacions que per un motiu o altre tenen el pintor mallorquí al mig.',
    '01.2': 'Agafant com a referents la teoria de les 6 persones, per la qual qualsevol persona està a 5 persones de distància de qualsevol persona del món; i l’efecte papallona, que explica com una petita alteració d’un element inicial pot provocar un gran impacte en la forma final, es teixeix una història que segueix un seguit de personatges que aparentment no tenen res a veure.',
    '02.1': 'Un noi pedaleja concentrat pel mig del camp mallorquí. Busca la possessió d’un reconegut pintor admirat, amb l’objectiu d’entregar-li una carta, de fer-li saber la seva devoció per ell i, si Déu vol, que el deixi treballar amb ell.',
    '03.1': 'Arriba. Una finca rural de la Mallorca profunda s’erigeix davant ell, amb una gran casa presidida per un antic molí, sense aspes, i un llarg hivernacle amb les parets pintades d’un color obscur.',
    '03.2': 'Resulten, però, inaccessibles per mor de la barrera i la murada de paret seca que la protegeixen.',
    '03.3': 'Es conforma, doncs, amb deixar la carta entre dues pedres de la murada, amb esperances de que un bon dia, si l’artista mai se n’adona que algú l’ha posat allà, decideixi llegir-la i contestar-la.',
    '04.1': 'Aquesta mai rep resposta, però: la ventisca se l’emporta i acaba dalt d’un arbre, inaccessible.',
    '05.1': 'La que si que rep resposta és una de la Junta de la Sagrada Família, que informa a l’inquilí que és un dels tres artistes que en el proper any podrà ser elegit com a encarregat d’acabar la majestuosa Façana de la Glòria del temple expiatori barceloní.',
    '06.1': 'Barceló(na). L’artista esboça una rialla. És com si l’encàrrec estàs fet per ell. Però d’on ve aquest topònim? Doncs de Barcelona, d’on sinó?',
    '06.2': 'Més concretament, el cognom troba els seus origens a la conquesta cristiana de Jaume I de l’illa de Mallorca del s. XIII.\n\nBarceló ve del gentilici Barcelon de Barcelona, que amb el temps va perdre la N.',
    '06.3': 'Tal com es recull en el Llibre de Repartiement de 1232 en que es declara el repartiment de l’illa a diversos llinatges de famílies catalanes, als Barceló, encapçalats per Miquel Barceló, els pertoca una sèrie de terrenys, especialment a Ciutat de Mallorca, i més en específic a l’est de l’illa, a Felanitx.',
    '07.1': 'I fins avui dia el cognom perdura en aquesta terra.\n\nFelanitx és terra de Barcelós: el meu avi, per exemple.',
    '07.2': 'D’altres, com Miquel Barceló, periodista, fou un gran cronista mallorquí i amb gran projecció nacional. Va escriure durant un seguit d’anys a El País, i molts dels seus textos han estat recollits en recopilatoris.',
    '07.3': 'Alguns han sigut editats, com «El cercle de Felanitx» (Anagrama, 2023), que recull Miquel Barceló per Miquel Barceló, una sèrie de textos i correspondències amb l’artista, o El terme de Manacor, on va viure el meu avi i d’on sóc jo.',
    '08.1': 'Però tornem a El País. L’artista, a més d’una carta amb la possible invitació a acabar el temple de Gaudí, també en rebé una altra.',
    '08.2': 'Una altra invitació, aquest cop a participar al commemoratiu dels 50 anys del diari. Se’l demanà obrà plàstica relacionada amb la trajectòria de la publicació, i així ho fé.',
    '08.3': 'El 4 de maig s’exposà una sèrie de diaris intervinguts per ell. La seva part del commemoratiu fou immortalitzada i promocionada en un reportatge realitzat pel reconegut fotoperiodista Samuel Aranda.',
    '09.1': 'El mateix Samuel Aranda que va arribar un dia d’imprevist a la taula on el meu antic company de pis Damià bevia una cervesa una tarda d’hivern amb una companya seva.',
    '09.2': 'Samuel s’assegué i conversaren.',
    '10.1': 'Damià, el mateix Damià que dies després entregà un documental per a un projeecte que fascinà tant al seu professor que aquest el convidà a participar en un que feia ell.',
    '10.2': 'Aquest nou documental versa sobre un pintor lleidatà, molt reconegut al món de l’art contemporani barcelonès.',
    '10.3': 'Tant és així, que la tasca del meu antic company fou la d’entrevistar tot aquest seguit d’artistes que estigueren en contacte amb ell; el primer d’aquests, Oscar Tusquets, l’arquitecte i dissenyador rere la prestigiosa marca BD design, a la seva vil·la a les afores de la Ciutat Comtal.',
    '11.1': 'Pocs dies després de registrar l’entrevista, quedo amb Damià, que m’explica la figura del polímata català, en aquell moment encara desconeguda per a mi i, des de la curiositat i interés per aquest home tan polifacètic, decideixo investigar-lo.',
    '11.2': 'Trobo un documental molt recent a Filmin que devoro en una asseguda, i allà el torno a trobar.',
    '11.3': 'Punyeteros mallorquins, sempre per tot. Aquest cop, però, em crida l’atenció una veu. Una veu que no es veu, pero que em resulta molt familiar, probablement d’algun poble proper al meu. Ho deixo passar.',
    '12.1': 'De cara al següent curs i per una sèrie de circumstàncies de la vida, em veig obligat a mudar-me de pis. Aquest cop, i després de deambular frustradament l’infern immobiliari d’aquesta ciutat, acabo al pis d’uns coneguts del meu poble, a Les Corts.',
    '13.1': 'Un bon dia, un dels meus nous companys de pis, en Xisco, em pica a la porta per demanar-me a veure si tenc un llibre (ja que en tenc molts) que li interessaria llegir.',
    '13.2': 'És l’autobiografia del ja anomenat pintor mallorquí, que vaig comprar farà un any, atret per la seva figura.',
    '13.3': 'Em diu què el vol llegir perquè un molt amic seu ha començat a fer feina al seu taller.',
    '14.1': 'L’investigo, ja que no em sona de res, i me n’adono que és d’un poble molt aprop del meu i, molt probablement, la veu que vaig sentir de fons a aquell documental de Tusquets.',
    '14.2': 'També, quan el busco a Instagram, i veig que és també el dissenyador de la portada del primer disc d’un músic del meu poble amb el qual vaig compartir escenari aquest estiu, ja que vam tocar al mateix festival.',
    '15.1': 'Aquest concert va ser gravat per un company meu, i poc després d’això em va mandar tots els arxius del nostre concert. Havia tardat molt perquè tenia altres projectes entre mans.',
    '15.2': 'Quan em poso a revisar tot el material me n’adono a una seqüència on es veu el públic, que a primera fila del meu concert hi ha un jove artista mallorquí (Lluís Vecina), amb el qual no he interactuat mai, però que conec de vista, com molta altra gent de l’illa.',
    '15.3': 'Ignoro aquest fet fins la setmana següent de rebre els videos.',
    '16.1': 'Una tarda d’octubre, em reuneixo amb uns amics catalans que han escrit una obra de teatre i em volen per a fer la música d’aquesta.',
    '16.2': 'A tot això, un d’aquests amics, que treballa amb l’artista barceloní Frederic Amat, em conta que justament un mallorquí que parla com jo ha començat a treballar amb Amat.',
    '17.1': 'Per la meva sorpresa, aquest artista no és ni més ni menys que el mateix que vaig reconèixer a la gravació del meu concert cantant a ple pulmó a primera fila, que casualment, quan em mostren una foto seva per corroborar si es ell, em me n’adono que porta una camiseta q em resulta familiar',
}


def pack_pieces(pairs: list[tuple[str, str | None]]) -> list[dict]:
    """Fills each box to three lines, word by word. A new shot starts a box only when the current one is already nearly full."""
    words: list[tuple[str, str | None]] = []
    for key, shot in pairs:
        bits = re.sub(r'\s+', ' ', TEXTS[key]).strip().split(' ')
        words.append((bits[0], shot))
        words.extend((word, None) for word in bits[1:])
    chunks: list[dict] = []
    current: dict = {'words': [], 'shot': None}

    def length(items: list[str]) -> int:
        return len(' '.join(items))

    for word, shot in words:
        if shot and current['words'] and length(current['words']) >= 110:
            chunks.append(current)
            current = {'words': [], 'shot': shot}
        if current['words'] and length(current['words'] + [word]) > LIMIT:
            chunks.append(current)
            current = {'words': [word], 'shot': shot}
        else:
            if shot and current['shot'] is None:
                current['shot'] = shot
            current['words'].append(word)
    if current['words']:
        chunks.append(current)
    if len(chunks) >= 2 and length(chunks[-1]['words']) < 70:
        while length(chunks[-1]['words']) < 85 and length(chunks[-2]['words']) > 90:
            chunks[-1]['words'].insert(0, chunks[-2]['words'].pop())
    original = re.sub(r'\s+', ' ', ' '.join(TEXTS[key] for key, _ in pairs)).strip()
    folded = ' '.join(' '.join(chunk['words']) for chunk in chunks)
    if folded != original:
        raise SystemExit(f'El text no coincideix:\n{original}\n---\n{folded}')
    return [{'texts': [' '.join(chunk['words'])], 'shot': chunk['shot']} for chunk in chunks]


def asset(id_, file, shot=None, **extra):
    entry = {'id': id_, 'file': file, 'layer': extra.pop('layer', 0), 'status': 'final'}
    if shot:
        entry['shot'] = shot
    entry.update(extra)
    return entry


def scene(id_, title, page, pieces, images, transitions=('fade', 'fade'), shots=None, cues=None, audio=None):
    fragments = []
    for chunk in pack_pieces(pieces):
        fragment = {'text': chunk['texts'][0]}
        if chunk['shot']:
            fragment['shot'] = chunk['shot']
        fragments.append(fragment)
    return {
        'id': id_, 'title': title, 'sourcePage': page, 'status': 'ready',
        'shots': shots or [],
        'visualAssets': images,
        'narrativeFragments': fragments,
        'animationCues': cues or [],
        'audioCues': audio or [],
        'transitionIn': {'type': transitions[0]},
        'transitionOut': {'type': transitions[1]},
    }


def flat(draw_at) -> Image.Image:
    small = Image.new('RGB', (W // 2, H // 2), INK_T)
    draw_at(ImageDraw.Draw(small))
    return small.resize((W, H), Image.Resampling.NEAREST)


def pictures():
    sketch = REF / 'sketches' / '03_ciclista_esboc.png'
    Image.fromarray(mono(framed(Image.open(sketch), 'cover'))).save(SCENES / '02-bicicleta' / 'background.png')
    damia = SCENES / '10-documental' / 'damia.png'
    Image.fromarray(mono(framed(Image.open(REF / 'characters' / '07_damia_foto.png'), 'contain'))).save(damia)

    def door(d):
        d.rectangle((40, 8, 88, 70), outline=PAPER_T)
        d.rectangle((46, 16, 82, 40), outline=PAPER_T)
        d.rectangle((46, 44, 82, 64), outline=PAPER_T)
        d.point((78, 36), fill=PAPER_T)
        d.line((20, 70, 108, 70), fill=PAPER_T)
    (SCENES / '13-xisco-llibre').mkdir(parents=True, exist_ok=True)
    flat(door).save(SCENES / '13-xisco-llibre' / 'porta.png')

    def meeting(d):
        d.polygon([(20, 70), (108, 70), (96, 40), (32, 40)], outline=PAPER_T)
        d.rectangle((46, 48, 78, 58), outline=PAPER_T)
        d.line((50, 51, 74, 51), fill=PAPER_T)
        d.line((50, 54, 66, 54), fill=PAPER_T)
        for x in (24, 70, 100):
            d.ellipse((x, 16, x + 16, 32), outline=PAPER_T)
            d.line((x + 8, 32, x + 8, 44), fill=PAPER_T)
    (SCENES / '16-teatre').mkdir(parents=True, exist_ok=True)
    flat(meeting).save(SCENES / '16-teatre' / 'background.png')

    arrow = Image.new('RGBA', (10, 14), (0, 0, 0, 0))
    draw = ImageDraw.Draw(arrow)
    draw.polygon([(5, 13), (0, 4), (3, 4), (3, 0), (7, 0), (7, 4), (10, 4)], fill=(*PAPER_T, 255))
    arrow.save(SCENES / '15-concert' / 'fletxa.png')


def main():
    corts_windows = asset(
        'corts-finestres', 'assets/scenes/12-les-corts/finestres.png', 'contrapicat',
        x=74, y=38, layer=1, frames=16, frameWidth=8, fps=4, loop=True, autoplay=True,
    )
    story = {
        'title': 'Barceló, sobretot',
        'language': 'ca',
        'source': 'Copia de portada.pdf',
        'view': {'width': 256, 'height': 144},
        'scenes': [
            {
                'id': '00-portada', 'title': 'Portada', 'kind': 'cover', 'sourcePage': 1, 'status': 'ready',
                'visualAssets': [asset('portada-fons', 'assets/scenes/00-portada/background.png')],
                'narrativeFragments': [], 'animationCues': [], 'audioCues': [],
                'transitionIn': {'type': 'fade'}, 'transitionOut': {'type': 'fade'},
            },
            scene('01-proleg', 'Pròleg', 2, [('01.1', None), ('01.2', None)],
                  [asset('proleg-fons', 'assets/scenes/01-proleg/background.png')]),
            scene('02-bicicleta', 'El noi amb bicicleta', 3, [('02.1', None)],
                  [asset('bici-fons', 'assets/scenes/02-bicicleta/background.png')], ('fade', 'cut')),
            scene('03-possessio', 'La possessió', 3,
                  [('03.1', 'finca'), ('03.2', None), ('03.3', 'murada')],
                  [asset('finca', 'assets/scenes/03-possessio/background.png', 'finca'),
                   asset('murada', 'assets/scenes/04-carta-i-vent/background.png', 'murada')],
                  ('cut', 'cut'), ['finca', 'murada']),
            scene('04-carta-i-vent', 'La carta i el vent', 4, [('04.1', None)],
                  [asset('carta', 'assets/scenes/04-carta-i-vent/background.png')], ('cut', 'dissolve')),
            scene('05-sagrada-familia', 'La Sagrada Família', 4, [('05.1', None)],
                  [asset('sagrada', 'assets/scenes/05-sagrada-familia/background.png')], ('dissolve', 'fade')),
            scene('06-barcelona', "L'origen del cognom Barceló", 5,
                  [('06.1', 'barcelona'), ('06.2', None), ('06.3', 'mapa')],
                  [asset('barcelona', 'assets/scenes/05-sagrada-familia/background.png', 'barcelona'),
                   asset('mapa', 'assets/scenes/06-barcelona/background.png', 'mapa')],
                  ('fade', 'dissolve'), ['barcelona', 'mapa']),
            scene('07-felanitx-manacor', 'Felanitx, Manacor i els llibres', 5,
                  [('07.1', 'felanitx'), ('07.2', 'llibres'), ('07.3', 'portada')],
                  [asset('felanitx', 'assets/scenes/06-barcelona/background.png', 'felanitx'),
                   asset('llibres', 'assets/scenes/08-el-pais-samuel-aranda/diaris.png', 'llibres'),
                   asset('cercle', 'assets/scenes/07-felanitx-manacor/background.png', 'portada')],
                  ('dissolve', 'fade'), ['felanitx', 'llibres', 'portada']),
            scene('08-el-pais-samuel-aranda', 'El País i Samuel Aranda', 6,
                  [('08.1', 'diaris'), ('08.2', None), ('08.3', 'retrat')],
                  [asset('diaris', 'assets/scenes/08-el-pais-samuel-aranda/diaris.png', 'diaris'),
                   asset('retrat', 'assets/scenes/08-el-pais-samuel-aranda/retrat.png', 'retrat')],
                  ('fade', 'fade'), ['diaris', 'retrat']),
            scene('09-bar', 'La trobada al bar', 6,
                  [('09.1', 'pla-general'), ('09.2', 'amb-samuel')],
                  [asset('bar-general', 'assets/scenes/09-bar/pla-general/background.png', 'pla-general'),
                   asset('bar-samuel', 'assets/scenes/09-bar/amb-samuel/background.png', 'amb-samuel')],
                  ('fade', 'fade'), ['pla-general', 'amb-samuel'],
                  audio=[{'fragment': 0, 'sound': 'assets/audio/ambient-bar.ogg', 'action': 'play', 'loop': True, 'volume': 0.25}]),
            scene('10-documental', 'Damià i el documental', 7,
                  [('10.1', 'damia'), ('10.2', None), ('10.3', 'entrevista')],
                  [asset('damia', 'assets/scenes/10-documental/damia.png', 'damia'),
                   asset('entrevista', 'assets/scenes/10-documental/background.png', 'entrevista')],
                  ('fade', 'cut'), ['damia', 'entrevista']),
            scene('11-televisor', 'El documental i la veu misteriosa', 7,
                  [('11.1', 'trobada'), ('11.2', 'televisor'), ('11.3', None)],
                  [asset('trobada', 'assets/scenes/10-documental/damia.png', 'trobada'),
                   asset('televisor', 'assets/scenes/11-televisor/background.png', 'televisor')],
                  ('cut', 'fade'), ['trobada', 'televisor']),
            scene('12-les-corts', 'Les Corts', 8, [('12.1', 'contrapicat')],
                  [asset('corts-fons', 'assets/scenes/12-les-corts/background.png', 'contrapicat'), corts_windows],
                  ('fade', 'cut'), ['contrapicat'],
                  audio=[{'fragment': 0, 'sound': 'assets/audio/ambient-carrer-nit.ogg', 'action': 'play', 'loop': True, 'volume': 0.2}]),
            scene('13-xisco-llibre', "Xisco i l'autobiografia", 8,
                  [('13.1', 'porta'), ('13.2', 'portada'), ('13.3', 'taller')],
                  [asset('porta', 'assets/scenes/13-xisco-llibre/porta.png', 'porta'),
                   asset('autobiografia', 'assets/scenes/13-xisco-llibre/portada.png', 'portada'),
                   asset('taller', 'assets/scenes/13-xisco-llibre/taller.png', 'taller')],
                  ('cut', 'dissolve'), ['porta', 'portada', 'taller']),
            scene('14-grafiti', "L'amic de Xisco", 8, [('14.1', None), ('14.2', None)],
                  [asset('grafiti', 'assets/scenes/14-grafiti/background.png')], ('dissolve', 'fade')),
            scene('15-concert', 'El concert i Lluís Vecina', 9, [('15.1', 'concert'), ('15.2', None), ('15.3', None)],
                  [asset('concert', 'assets/scenes/15-concert/background.png', 'concert'),
                   asset('fletxa', 'assets/scenes/15-concert/fletxa.png', 'concert', x=150, y=78, layer=2, hiddenUntilCue=True)],
                  ('fade', 'cut'), ['concert']),
            scene('16-teatre', "L'obra de teatre", 9, [('16.1', None), ('16.2', None)],
                  [asset('reunio', 'assets/scenes/16-teatre/background.png')], ('cut', 'cut')),
            scene('17-camiseta', 'La camiseta', 9,
                  [('17.1', 'mobil')],
                  [asset('mobil', 'assets/scenes/16-mobil-camiseta/mobil.png', 'mobil'),
                   asset('camiseta', 'assets/scenes/16-mobil-camiseta/camiseta.png', 'camiseta')],
                  ('cut', 'fade'), ['mobil', 'camiseta']),
        ],
    }
    # The shirt appears on the fragment that names it, and the arrow when Lluís is named.
    last = story['scenes'][-1]
    for index, fragment in enumerate(last['narrativeFragments']):
        if 'camiseta' in fragment['text']:
            fragment['shot'] = 'camiseta'
            break
    concert = story['scenes'][-3]
    for index, fragment in enumerate(concert['narrativeFragments']):
        if 'Lluís Vecina' in fragment['text']:
            concert['animationCues'] = [{'fragment': index, 'asset': 'fletxa', 'action': 'show'}]
            break
    out = ROOT / 'public' / 'data' / 'story.ca.json'
    out.write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding='utf-8')
    total = sum(len(s['narrativeFragments']) for s in story['scenes'])
    longest = max(len(f['text']) for s in story['scenes'] for f in s['narrativeFragments'])
    print(f'{total} fragments, longest {longest} characters')


if __name__ == '__main__':
    main()
