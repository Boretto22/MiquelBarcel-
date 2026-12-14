# Storyboard

Estat del text: **cap fragment narratiu introduït**. El text literal del PDF encara no és al projecte; el motor mostra «Text pendent: «Copia de portada.pdf», pàgina N» amb estil de nota (no narratiu).

| Id | Escena | Pàg. | Plans | Transició entrada / sortida | Estat |
|---|---|---|---|---|---|
| 00-portada | Portada | 1 | únic | fosa / fosa | fons pendent (AR-00-01) |
| 01-proleg | Pròleg | 2 | únic | fosa / fosa | text i art pendents |
| 02-bicicleta | El noi amb bicicleta | 3 | general | fosa / tall | pendent |
| 03-possessio | La possessió | 3 | general → paret seca | tall / tall | pendent |
| 04-carta-i-vent | La carta i el vent | 4 | carta → arbre → 2a carta | tall / dissolució | pendent |
| 05-sagrada-familia | Sagrada Família | 4 | exterior | dissolució / fosa | pendent |
| 06-barcelona | Barceló(na) | 5 | Barcelona → mapa de Mallorca → Felanitx | fosa / dissolució | pendent |
| 07-felanitx-manacor | Felanitx, Manacor i els llibres | 5 | vistes aèries → llibres | dissolució / fosa | pendent |
| 08-el-pais-samuel-aranda | El País i Samuel Aranda | 6 | taula de diaris → retrat | fosa / fosa | pendent |
| **09-bar** | El bar | 6 | **pla-general → pla-mitja** | fosa / fosa | **proposta per validar** |
| 10-documental | El documental de Damià | 7 | rodatge | fosa / tall | pendent |
| 11-televisor | El televisor i la veu misteriosa | 7 | televisor | tall / fosa | pendent |
| **12-les-corts** | Les Corts | 8 | **contrapicat nocturn** | fosa / tall | **art aprovat**, text pendent |
| 13-xisco-llibre | Xisco i el llibre | 8 | porta → llibre → foto del taller | tall / dissolució | pendent |
| 14-grafiti | El grafiti | 8 | grafiti → portada del disc | dissolució / fosa | pendent |
| 15-concert | El concert | 9 | gravació del públic | fosa / tall | pendent |
| 16-mobil-camiseta | El mòbil i la camiseta | 9 | reunió → mà amb mòbil → camiseta | tall / fosa | pendent |

## Escenes de prova

### 09 — El bar
- Fragment 0 → `pla-general`: situa l'espai (barra, prestatgeries, apliques, rajoles, finestra d'hivern, taula amb Damià, la companya i la cadira lliure).
- Fragment 1 → `pla-mitja` (tall): taula; reflexos animats als tassons (bucle, 4 fps). Aquí s'ha d'executar una sola vegada l'arribada de Samuel Aranda (`bar-samuel-arriba`, pendent de referència fotogràfica).
- Quan hi hagi el text, cada fragment indicarà el seu pla amb `shot`.

### 12 — Les Corts
- Pla únic contrapicat nocturn segons l'esbós (`references/sketches/08_edificis_les_corts_esboc.png`).
- Animació ambiental: una finestra s'apaga ~6 s de cada 12 i el televisor del balcó parpelleja (4 fps).
