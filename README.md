# mohammed-elhaj.github.io

Source for my portfolio at [mohammed-elhaj.github.io](https://mohammed-elhaj.github.io).
Static pages (HTML, CSS and a little JavaScript), served by GitHub Pages. No build step.

## Layout

- `index.html`: home page (English)
- `case-studies/`: case studies (Arabic retrieval research, Arabic voice agents, muan.sa)
- `ar/`: the Arabic version of the home page and every case study, right to left
- `styles.css`: one stylesheet for both languages (logical CSS properties, light and dark mode)
- `assets/og-image.png`, `assets/og-image-ar.png`: link-preview images

## Tools

- `tools/diagrams.py` regenerates the inline SVG diagrams on the case-study pages
  (between `<!-- diagram:… -->` markers). Run `python3 tools/diagrams.py`.
- `tools/og_image.py` redraws the link-preview images with Pillow.
  Run `python3 tools/og_image.py FONT_DIR` (see the script for the fonts it needs).
