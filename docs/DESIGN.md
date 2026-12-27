# Design

The idea: every tool here shows its evidence, so the profile does too. Each project gets one figure, drawn from data that project really produced. No stock graphics, no third-party widgets.

## Pieces

| Piece | Files | Rule |
|---|---|---|
| Wordmark | `assets/brand/banner-*.svg` | Name in Geist SemiBold, claim in Geist Regular. Once, at the top. |
| Monogram | `assets/brand/monogram-*.svg` | M and F share a stem: the right leg of the M is the stem of the F, whose arms carry the accent. |
| Project figures | `assets/figures/<project>-*.svg` | One per featured project, data and source in `data/figures.json`. |
| Stats | `assets/stats-*.svg` | Three numbers, near the end of the page. |

## Colour

| Role | Light | Dark | Used for |
|---|---|---|---|
| Ink | `#1F2328` | `#F0F6FC` | names, numbers |
| Muted | `#59636E` | `#9198A1` | labels |
| Mid | `#8C959F` | `#7D8590` | a chart tone between faint and ink, never text |
| Faint | `#D1D9E0` | `#3D444D` | rules, the uninteresting part of a chart |
| Accent | `#0B7285` | `#5CC8DB` | the one thing the figure is about |

Ink, muted and faint are GitHub's own text and border colours, so figures sit on the page without a box. Backgrounds stay transparent. Ink, muted and accent have at least 4.5:1 contrast on GitHub's page background; faint never carries text. Meaning never depends on colour alone: a sign, a label or a legend says the same.

## Type

Geist and Geist Mono (OFL, in `fonts/`), written out as outlines, because an SVG shown as an image can't load fonts. Mono is for things that are code: names, paths, sizes.

## Sizes

- Wide figures are 880 units for GitHub's 846 px column, narrow ones 400 units for windows up to 1011 px (below that GitHub's column is too small for the wide ones). Narrow figures are laid out again, not scaled down.
- Smallest text: 14 units.
- Each figure repeats its content in the `alt` text, and the project is described in plain Markdown next to it.
- The repoville city is the only thing that moves. It turns once and stops, and there is a still for `prefers-reduced-motion`.
