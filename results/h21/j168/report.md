# j168: VLAD encoding of route frames (H21b, exploratory, dev only)

**Answer (measured, label-free): the family stops before any score.** The rule that picks the codebook size K and the
dimension d was committed in `9e96e1d` before any H21b output. It needs a cell where at most 5% of failing-route pairs
share no codeword. At all six scouted cells the share was 12.1% to 45.3%, so the rule stops. There is no source, no
pool, no score and no lead. j169 to j172 were not run.

## What was tried and why

The closest earlier rows describe a route by which codeword or mixture component its frames fall in: the topic model
over quantised frames (j108), the information bottleneck over quantised frames (j123), the mixture of probabilistic PCA
(j143) and the Dirichlet-process mixture (j148). VLAD (vector of locally aggregated descriptors) keeps more: per
codeword, it sums how far the route's frames sit from that codeword (the residuals). So two routes that visit the same
codewords from different sides get different vectors. The citations (Jegou et al. 2010; Arandjelovic and Zisserman
2013) are not in `upstream-99p/docs/CITATION_AUDIT.md`. Both primary texts were read on 2026-12-19
(`results/h21/cite-audit-neurips-20261219-r25.md`): Jegou et al. 2010, eq. 1, sums the residuals x − c_i per
codeword, and the next line scales the vector to unit length; Arandjelovic and Zisserman 2013, Sec. 4, scale each codeword's
block to unit length and then the whole vector. Both steps as used here are verified. The script also replaces every
entry by its signed square root after the intra-normalisation. That is the power normalisation of Perronnin, Sanchez
and Mensink 2010 (eq. 15, sign(z)|z|^alpha with alpha = 0.5; primary read 2026-12-19). Arandjelovic and Zisserman 2013,
Sec. 2.1, credit its use on VLAD to Jegou and Chum 2012 and Jegou et al. 2012 (neither read), and they compare it with
intra-normalisation as an alternative, never one after the other. So its place after the intra-normalisation is this
report's own choice. VLFeat's VLAD documentation applies the square root
before the per-block normalisation.

Recipe: `src/discovery/j168_vlad.py`; commands: `results/h21/j168/commands.sh`; row and rules:
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`, section j168+.

## Label-free scout (measured, one run, `j168-labelfree.txt`)

The three gates passed: both files agree on routes and outcomes, the frame space's route points equal m15's points,
and Ward on m15's points reproduces `m15-source.json`.

| K | d | pairs sharing no codeword | pairs farther than disjoint (cosine > 1) | distinct codewords per route (median) | groups of 1-2 at cuts 2, 3, 5 | grouping stability |
|---|---|---|---|---|---|---|
| 16 | 16 | 0.178 | 0.403 | 5 | 0 | 0.601 |
| 16 | 32 | 0.121 | 0.464 | 6 | 0 | 0.819 |
| 32 | 16 | 0.303 | 0.360 | 6 | 0 | 0.459 |
| 32 | 32 | 0.247 | 0.406 | 7 | 0 | 0.611 |
| 64 | 16 | 0.453 | 0.307 | 8 | 0 | 0.463 |
| 64 | 32 | 0.403 | 0.326 | 8 | 0 | 0.542 |

The second condition (no group of 1 or 2 routes at cuts 2, 3 and 5) held at every cell. The no-overlap condition
failed at every cell. Replaying the committed `choose` on this table raises the same stop.

## What it means

- A route's 21 to 50 frames fall in only 5 to 8 codewords (median). So many pairs of failing routes share none. Their
  VLAD vectors are orthogonal, and their cosine distance is exactly 1, whatever their residuals are. The residuals
  only separate routes that already share a codeword, so the encoding's main point is lost for 12% to 45% of pairs.
- The residuals do act where they can: 31% to 46% of pairs sit farther apart than two disjoint routes. So pairs that
  share codewords but sit on opposite sides of them are pushed past the disjoint pairs. The distance order is then
  mixed with a large block of ties at 1.
- No match to m15 or m23 and no co-membership check were computed, because no source was built.

## Limits

- The scout ran once (codebook seed 0 for the table, seeds 1 and 2 and five 80% subsamples inside the stability
  column). It was not rerun in this session; the rule was replayed on the saved table only.
- The trend (fewer codewords and more dimensions give less no-overlap) points at K below 16. That is outside the grid
  fixed before the output, and choosing it now would be tuning to pass the rule. It is not done.
- A Fisher vector with a diagonal Gaussian mixture uses soft assignment, so every route touches every component and
  the no-overlap problem is gone by construction. The brief allowed it only if label-free output justified it. It is
  left as a separate family for the orchestrator to decide, to be written before any output. It is not a j169 try.
- The `pool_axes.py` and `match.py` tracebacks at the end of `j168-labelfree.txt` come from the missing source file
  after the stop. They are not a separate failure.
- Tried count: 315 on `origin/main` (`725c6c9`); j168 was not scored, so it does not add one. The orchestrator
  reconciles.
