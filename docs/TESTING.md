# Proves

```powershell
cmd /c "npm run build"        # tipus + compilació a dist/
cmd /c "npm run test:static"  # dist/ servit dins una subcarpeta (com itch.io): sense peticions externes, font carregada
cmd /c "npm test"             # Playwright sobre el servidor de desenvolupament
```

## Què es comprova automàticament (`tests/engine.spec.ts`)

Les proves de motor injecten un guió de prova propi; el guió real no es modifica mai.

- El fitxer real `story.ca.json` carrega i valida.
- L'escriptura progressiva no desplaça el text; una pulsació el completa; la segona avança.
- Una pulsació = un pas; les repeticions d'una tecla mantinguda s'ignoren.
- Res no avança sol (4 s d'espera).
- Enrere, marca de text pendent, final en negre i retorn a la portada.
- Pausa: la tecla no avança amb el menú obert; la configuració es desa; reiniciar demana confirmació.
- Canvas de 256 × 144, escala sencera i `image-rendering: pixelated`.

## Revisió manual (fase 4)

Captures a escala ×4 dins el motor a `references/screenshots/motor-*.png`, i les il·lustracions soles ampliades a `references/screenshots/*@4x.png`.

Per a cada escena de prova:

1. Textura i materials (fusta, vidre, rajola, pedra, façanes).
2. Contrast i negres profunds.
3. Escala de píxel coherent i sense desenfocament.
4. Coherència cromàtica entre plans.
5. Llegibilitat del text en un projector.
6. Silueta dels personatges i del mobiliari.
7. Llum integrada, sense cercles.
8. Fidelitat a l'esbós i a les fotos del creador.
