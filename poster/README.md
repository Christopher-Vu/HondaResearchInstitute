# Symposium poster

- `poster.pdf`, `poster-preview.png`: Chris's version.
- `poster-v2.html`: 36 x 24 in landscape version for the CDSS symposium. Self-contained
  (images inlined; Alegreya is embedded). Open in Chrome and print to PDF with
  margins set to none and background graphics on; the page size is set to 36 x 24 in.

The right column's chart and "What it means" are the final blind UniAD read of 2026-11-25
(`docs/research/comparison-table.md`, UniAD primary; the random-groups line is the post hoc
chance check in `results/h21/chance-floor/report.md`). The "Targeted retraining did not help" card is
Lane P's one closed-loop read of 2026-12-06 (`results/closed-loop/score-P.json`). Every other number is dev data from
`docs/research/dev-report.md` and its `data/` files. `poster-v2.pdf` and `poster-v2-preview.png`
are exports of `poster-v2.html`.

## poster-v3

`poster-v3.html` presents the findings of the mock paper, `docs/mock-paper/neurips/main.tex`
(and `mock-paper-neurips.pdf`). Every number on it is copied from that file, where each carries
its source tag. The three figures are `fig-forest.svg`, `fig-transfer.svg` and
`fig-closed-loop.svg`, inlined unchanged except for scale and font (Alegreya); they are made by
`docs/mock-paper/figures/make_figures.py` from `docs/research/comparison-table.md`,
`results/h21/chance-floor/chance.json`, `results/h21/chance-floor/report.md`,
`results/closed-loop/score-P.json` and `results/closed-loop/score-T.json` (TF++). The head, styles,
title band, logos, author line and footer are copied from `poster-v2.html`. The column A diagram
is hand-drawn and carries no data. `poster-v3.pdf` and `poster-v3-preview.png` are headless
Chrome exports of `poster-v3.html`, regenerated 2026-12-24. The "What held on the blind model" caption names the two
fresh-seed tests without their ratios, because it has no room for the limits; the numbers are in
`results/h27/report.md` and `results/h27b/report.md`.
