# Design

One picture at the top, six posters, little text. Every poster is drawn from data its project really produced. No stock graphics, no third-party widgets.

## Pieces

| Piece | File | Made by |
|---|---|---|
| Header: my name above the repoville city at dusk | `assets/posters/header.webp` | `scripts/render_scenes.py` |
| Poster for repoville | `assets/posters/repoville.webp` | `scripts/render_scenes.py` |
| Posters for the other five projects | `assets/posters/<project>.svg` | `scripts/render_figures.py` from `data/figures.json` |

## Rules

- **One colour per project**, one ink for everything on it: `#14172F`. plinkfx `#FFC44D`, hexvero `#FF8A6B`, dockdu `#86BDFF`, proxy-scraper `#6FD9AE`, spillage `#C3AEFF`, repoville `#F2DCC0`.
- **The same file for light and dark.** Posters bring their own background, so they need no theme versions.
- **No width conditions in `<picture>`.** For visitors with a fixed theme, GitHub replaces the whole `media` attribute of theme sources. Posters are 418 px wide instead: two fit next to each other in the 846 px column, and on phones they stack.
- **Type:** Geist and Geist Mono (OFL, in `fonts/`), written out as outlines, because an SVG shown as an image can't load fonts. Mono is for code, names and sizes. Nothing smaller than 15 units.
- **On a poster:** name, two short lines, one drawing. Everything else goes into the details at the end of the README.
