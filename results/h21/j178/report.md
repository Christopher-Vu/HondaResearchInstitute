# j178: Fisher vectors of route frames (H21b, exploratory, dev only)

**Answer (measured, label-free): the family stops before any score.** The rule that picks the mixture size K and the
dimension d was committed in `3847995` before any H21b output. It needs a cell where at most 5% of failing-route pairs
have a soft overlap under 0.01. At all six scouted cells (j168's grid) the share was 13.5% to 40.5%, so the rule stops.
There is no source, no pool, no score and no lead. j179 to j182 were not run. The tried count stays at 319.

## What was tried and why

j168 (VLAD) stopped because hard codeword assignment left many failing-route pairs sharing no codeword. Their vectors
were orthogonal, so their cosine distance was exactly 1 (`results/h21/j168/report.md`). A Fisher vector replaces the
hard assignment with soft responsibilities from a diagonal Gaussian mixture. Each route is described by the gradient
of its frames' average log-likelihood with respect to each component's mean and standard deviation, whitened by the
diagonal Fisher information (Perronnin, Sanchez and Mensink 2010, eqs. 5 to 8; the paper's title is "Improving the
Fisher kernel for large-scale image classification"). In principle every frame gives every component a share, so no pair is
exactly disjoint. The rule tests whether that holds in practice. A route's soft occupancy is its mean responsibility
per component, and two routes' soft overlap is the sum over components of the smaller of their two occupancies.

Recipe: `src/discovery/j178_fisher.py` (tests `tests/test_j178_fisher.py`, 9 pass). Commands:
`results/h21/j178/commands.sh`. Row and rules: `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`, section j178+.

Citation: the bibliographic record was checked on the web on 2026-12-14. It is ECCV 2010, LNCS 6314, pp. 143-156,
doi 10.1007/978-3-642-15561-1_11, verified against Crossref, OpenAlex and Semantic Scholar
(`results/h21/cite-audit-methods-20261214-r21.md`).
The paper's body was read on 2026-12-19 in the authors' copy (`results/h21/cite-audit-neurips-20261219-r25.md`). Its eqs. 7 and 8 are
the gradients for the means and standard deviations with their factors 1/(T sqrt(w_k)) and 1/(T sqrt(2 w_k)); eq. 15
is the power normalisation sign(z)|z|^alpha, with alpha = 0.5 found "a reasonable value"; and "we apply the power
normalization first and then the L2 normalization". So the formulas and the order used here are verified (before that
read they were partly verified from the VLFeat documentation and Chatfield et al. 2014). The paper is not in
`upstream-99p/docs/CITATION_AUDIT.md`. It says "power normalization"; "improved Fisher kernel" and "improved Fisher
vector" paraphrase its title.

## Label-free scout (measured, one run, `j178-labelfree.txt`)

The gates passed, because the script reached the scout. The gates check that both files agree on routes and
outcomes, that the frame space's route points equal m15's points, and that Ward on m15's points reproduces
`m15-source.json`.

| K | d | largest responsibility (median, failing frames) | pairs with soft overlap < 0.01 | same, hard (most likely component) | j168 VLAD, hard | distinct components per route (median) | cosine distance within 0.01 of 1 | groups of 1-2 at cuts 2, 3, 5 | grouping stability |
|---|---|---|---|---|---|---|---|---|---|
| 16 | 16 | 0.9999 | 0.141 | 0.150 | 0.178 | 4 | 0.28 | 0 | 0.694 |
| 16 | 32 | 1.0000 | 0.135 | 0.144 | 0.121 | 4 | 0.35 | 1 | 0.506 |
| 32 | 16 | 0.9999 | 0.219 | 0.236 | 0.303 | 6 | 0.41 | 0 | 0.699 |
| 32 | 32 | 1.0000 | 0.224 | 0.230 | 0.247 | 6 | 0.45 | 0 | 0.597 |
| 64 | 16 | 1.0000 | 0.405 | 0.422 | 0.453 | 7 | 0.57 | 0 | 0.542 |
| 64 | 32 | 1.0000 | 0.377 | 0.391 | 0.403 | 7 | 0.60 | 0 | 0.471 |

Replaying the committed `choose` on the saved table raises the same stop.

## What it means

- The mixture's responsibilities are effectively hard. The median failing frame gives one component 0.9999 or more of
  its weight. So a route's soft occupancy is almost its hard component counts. The soft no-overlap share sits only
  0.006 to 0.017 below the hard share under the same mixture, and close to j168's k-means share at the same cell.
- The argument that a Fisher vector avoids the problem by design needs responsibilities that spread across
  components. In 16 or 32 of m15's dimensions they do not, so the cause of j168's stop is still present.
- A pair whose occupancies barely overlap gets a nearly orthogonal Fisher vector. 28% to 60% of failing-route pairs
  sit within 0.01 of cosine distance 1, and the grouping would rest on near-ties, as with VLAD.
- No match to m15 or m23 and no co-membership check were computed, because no source was built.

## Limits

- The scout ran once (mixture seed 0 for the table; seeds 1 and 2 and five 80% subsamples inside the stability
  column).
- Changes that might pass the rule are not tried: tempering the posteriors (dividing log-likelihoods by a temperature),
  fewer components, or a looser line. Each would be chosen after reading this output in order to pass the rule.
  Like j168's report, this is a decision for the orchestrator. It needs a new family written before any output, and
  its own reason for the setting.
- The `time` result for the scout run was not captured, because `set -e` ended the block at the stop. The run took
  minutes on the laptop, not seconds.
- Tried count: 319 on `origin/main` (`ca0448d`). j178 was not scored, so it adds none. Another worker uses try
  numbers 325 and up, and the orchestrator reconciles.
