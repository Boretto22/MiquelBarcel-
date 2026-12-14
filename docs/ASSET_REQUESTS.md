# Fitxes de recursos

Totes les imatges: 256 × 144 (o la mida indicada), píxels quadrats nets, sense antialiàsing ni desenfocament, ombrejat només amb masses de color i tramat ordenat. Llum integrada, sense cercles radials. Sense text dins la imatge. Robes i espais contemporanis.

Estat: `proposta` = generada i integrada, esperant validació · `pendent` = no existeix.

---

## AR-00-01 · Portada · fons
- **Escena:** 00. **Estat:** pendent.
- **Referència:** cap; motiu de carta/paper/línia de grafit (document mestre §21).
- **Composició:** fons fosc gairebé pla amb textura de paper molt subtil; una línia de grafit o el cantó d'una carta en un terç inferior, sense cap imatge d'escenes posteriors. Deixar buit el centre (hi va el títol en HTML).
- **Perspectiva:** frontal, plana. **Paleta:** `#101015 #19242F #302623 #E3D4B5` (paper només en traços). **Llum:** cap font visible.
- **Prohibit:** marcs, ornaments, logotips, títol dins la imatge.
- **Transparència:** no. **Capes animables:** opcional, la línia de grafit dibuixant-se (8 fotogrames, 6 fps, una vegada).
- **Ruta:** `public/assets/scenes/00-portada/background.png`.

## AR-09-01 · Bar · pla general
- **Escena:** 09, fragment 0. **Estat:** proposta (`references/visual/generades/bar-pla-general-proposta-a.jpg`).
- **Referència:** `references/characters/07_damia_foto.png`.
- **Composició:** barra de fusta a l'esquerra amb prestatgeries d'ampolles i sortidor; paret del fons amb rajola verda a baix i arrebossat a dalt, dues apliques de llautó i quadres; finestra gran a la dreta; al centre, taula rodona amb Damià (cara a càmera), la companya (esquerra) i una cadira buida apartada.
- **Perspectiva:** a l'alçada dels ulls, un punt de fuga cap a la paret del fons. **Paleta:** dues tintes, `#101015` i `#F1E8D6`, amb tramat Bayer als tons mitjans.
- **Llum:** apliques càlides localitzades; llum freda grisa de tarda d'hivern per la finestra; racons en ombra profunda.
- **Textures:** vetes de fusta, juntes de rajola, vidre amb reflexos, paviment hidràulic.
- **A corregir:** a la finestra hi neva; ha de ser una tarda grisa sense neu.
- **Transparència:** no. **Ruta:** `public/assets/scenes/09-bar/pla-general/background.png`.

## AR-09-02 · Bar · pla mitjà
- **Escena:** 09, fragment 1. **Estat:** proposta (`bar-pla-mitja-proposta-b.jpg`).
- **Composició:** terç esquerre la companya de tres quarts; centre la taula amb dos tassons i Damià de cara; terç dret la cadira buida sencera, amb espai lliure per a l'arribada de Samuel; tall de finestra a la dreta.
- **Llum:** aplic a dalt a l'esquerra; contrallum fred sobre la cadira buida.
- **A corregir:** neu visible a la finestra.
- **Ruta:** `public/assets/scenes/09-bar/pla-mitja/background.png`.

## AR-09-03 · Bar · arribada de Samuel Aranda
- **Escena:** 09, fragment 1, s'executa una vegada. **Estat:** pendent — **falta una fotografia de Samuel Aranda**.
- **Composició:** Samuel entra pel costat dret, s'atura a la cadira buida i s'hi asseu. 6 fotogrames, 6 fps: entra (2), s'atura (1), separa la cadira (1), s'asseu (2). Ha de quedar assegut a l'últim fotograma.
- **Perspectiva i escala:** les mateixes que Damià al pla mitjà (cap ~22 px d'alçada).
- **Paleta:** la del pla mitjà; roba contemporània d'hivern.
- **Prohibit:** inventar-ne la cara o trets identificatius sense foto.
- **Transparència:** sí. **Mida:** tira de 6 × (amplada de la figura) × 144, col·locada a x/y del JSON.
- **Ruta:** `public/assets/scenes/09-bar/pla-mitja/samuel-arriba.png`.

## AR-09-04 · Bar · reflexos als tassons
- **Estat:** proposta (derivada amb `tools/derive_animations.py`). 6 fotogrames de 48 × 30, 4 fps, bucle; lluentor d'un píxel que recorre el costat de cada tassó.
- **Ruta:** `public/assets/scenes/09-bar/pla-mitja/reflexos.png`.

## AR-12-01 · Les Corts · fons
- **Escena:** 12. **Estat:** definitiu, aprovat per l'usuari tal com està (`les-corts-proposta-b.jpg`).
- **Referència:** `references/sketches/08_edificis_les_corts_esboc.png`.
- **Composició:** tres edificis; el central, més alt, toca el límit superior, amb quadrícula de finestres i porta doble; l'esquerre amb dos balcons i porta de garatge; el dret amb balcons i porta estreta; figura petita d'esquena davant la porta central; fanal a la dreta.
- **Perspectiva:** contrapicat amb verticals que convergeixen cap amunt.
- **Paleta:** dues tintes, `#101015` i `#F1E8D6`, amb tramat Bayer als tons mitjans.
- **Llum:** poques finestres enceses amb intensitats diferents; una finestra amb llum de televisor; fanal amb taca ambre tramada a la paret i la vorera.
- **Ruta:** `public/assets/scenes/12-les-corts/background.png`.

## AR-12-02 · Les Corts · finestres
- **Estat:** definitiu (derivat). 48 fotogrames de 84 × 52 a (108, 36), 4 fps, bucle de 12 s: la segona finestra encesa de la fila inferior s'apaga entre els fotogrames 20 i 43; el televisor parpelleja amb els tons de la seva rampa.
- **Ruta:** `public/assets/scenes/12-les-corts/finestres.png`.

---

## Escenes 01–08, 10, 11, 13–16

Les fitxes completes s'escriuran a la fase 5, un cop aprovades les escenes de prova i amb el text del PDF, perquè la composició de cada pla depèn dels fragments literals. Requisits ja fixats pel document mestre (§21) i referències disponibles: vegeu `ASSET_MANIFEST.md`.

## Àudio

| Id | So | Ruta | Estat |
|---|---|---|---|
| AU-09 | Ambient de bar molt discret (murmuri sense paraules intel·ligibles, gots) | `public/assets/audio/ambient-bar.ogg` | pendent |
| AU-12 | Carrer de nit llunyà | `public/assets/audio/ambient-carrer-nit.ogg` | pendent |
