# Direcció artística — Barceló, sobretot

Resum operatiu del document mestre. En cas de dubte mana, per aquest ordre: el PDF «Copia de portada.pdf», les instruccions del creador dins el PDF, la referència *3.0+1.0//El desig d'estar sol*, aquest document, les referències secundàries i, finalment, les decisions tècniques.

## Referència principal analitzada

S'ha executat *El desig d'estar sol* (Oriol Sabaté, Bitsy) al navegador. Captures a `references/main-reference/`.

- Una sola tinta (vermell o blau) sobre negre pur; resolució molt baixa.
- Text blanc bitmap dins una caixa negra que pot anar a dalt o a baix; indicador ▼ quan el text acaba.
- Línies curtes, ritme lent, només la fletxa avall per avançar.
- Plans cinematogràfics adaptats (enquadraments fixos, no exploració).

El que en prenem: la relació imatge/text, la senzillesa d'interacció, el ritme i el ▼. El que **no** en prenem: la història, les imatges ni la paleta d'una sola tinta (el document mestre demana textures i materials de 16 bits).

## Imatge

- Resolució interna 256 × 144, escalat sencer, `image-rendering: pixelated`, sense suavitzat, coordenades enteres, marges negres.
- Pantalla: 75 % imatge (256 × 144) + 25 % quadre de text (48 unitats), tot escalat pel mateix factor sencer.
- Dues tintes només, per decisió del 14/12/2026: negre `#101015` i paper `#F1E8D6`. El gris existeix només com a tramat Bayer, i només a la franja de tons mitjans; les ombres i les llums són masses planes.
- El tramat es calcula a 128×72 i es duplica, així cada punt fa 2×2 píxels i el dibuix es llegeix simplificat.
- Llum integrada a la il·lustració; prohibits els cercles radials sobreposats.

## Procés de producció dels fons (fase 3, pendent d'aprovació)

1. Proposta amb l'eina de generació d'imatges, amb l'esbós o la foto del creador com a referència i un encàrrec detallat (composició, perspectiva, paleta, llum, materials).
2. `tools/pixelize.py`: cada píxel final és la **mediana** del seu bloc 5 × 5 (manté les vores nítides), paleta limitada sense tramat i neteja de píxels solts de poc contrast (soroll JPEG, no detall).
3. `tools/derive_animations.py`: les capes animades es construeixen amb píxels de la mateixa il·lustració (una finestra s'apaga copiant la finestra fosca veïna; el televisor alterna tons de la seva pròpia rampa blava; lluentors als tassons amb el color més clar de la zona).
4. Revisió a escala real dins el motor (`references/screenshots/`).

Les imatges originals generades es conserven a `references/visual/generades/` per traçabilitat.

## Text

- Pixelify Sans (OFL), comprovada amb à è é í ò ó ú ü ç l·l ’ « » —.
- Text sempre en HTML, mai dins els PNG. 8 unitats de cos, 11 d'interlineat.
- Escriptura a 35 caràcters/s amb pauses després de puntuació (coma 0,15 s; punt i coma i dos punts 0,23 s; punt, interrogant i exclamació 0,38 s; punts suspensius 0,42 s).

## So

- Llapis: 8 grans de grafit sintetitzats (soroll filtrat amb la irregularitat de la fibra del paper), disparats per les lletres escrites amb intervals de 50–120 ms, volum i to variables. Els espais aixequen el llapis. S'atura en acabar, completar, pausar o canviar d'escena.
- Cap àudio abans del clic a «Començar».
- Ambients discrets per escena (pendents: `ASSET_REQUESTS.md`).

## Personatges

Només es representen trets visibles a les fotografies aportades. Sense foto suficient, el recurs queda pendent (cas de Samuel Aranda al bar).
