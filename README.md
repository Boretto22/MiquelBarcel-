# Barceló, sobretot

Experiència narrativa audiovisual per a navegador amb estètica de videojoc retro. L'espectador només controla el ritme.

- **Avançar:** clic, espai o fletxa avall · **Enrere:** fletxa esquerra · **Pausa:** Esc.

## Desenvolupament

```powershell
npm install
cmd /c "npm run dev"     # http://localhost:5173
cmd /c "npm run build"   # dist/ estàtic, rutes relatives
```

Per a itch.io: comprimir el contingut de `dist/` (amb `index.html` a l'arrel) i pujar-lo com a projecte HTML.

## On és cada cosa

- `public/data/story.ca.json` — escenes, fragments de text, plans, recursos, indicacions d'animació i so. El motor no conté cap text del guió.
- `public/assets/` — imatges, àudio i font.
- `src/` — motor (`engine/`), escriptura (`narrative/`), dibuix i transicions (`rendering/`), animació per fotogrames (`animation/`), so (`audio/`), interfície (`ui/`).
- `tools/` — conversió de propostes a la graella de 256 × 144 i derivació de capes animades.
- `docs/` — direcció artística, storyboard, inventari, fitxes de recursos i proves.
