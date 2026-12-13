# j133-j134: Poincare-ball embedding of the routes' neighbour graph (exploratory, dev, H21b only)

ANSWER_PLACEHOLDER

## Which family, and why

No earlier row embeds routes in a negatively curved space: `grep -i "hyperbolic\|poincar"` over
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`, `docs/`, `research/` and `results/h21/` found nothing
(2026-12-13).

A tree with branching b has b^depth leaves. In a few flat (Euclidean) dimensions those leaves must crowd together. The
volume of a hyperbolic ball grows exponentially with its radius, so a tree fits there with low distortion. Poincare
embeddings (Nickel and Kiela 2017) use this. The citation is not in `upstream-99p/docs/CITATION_AUDIT.md`, so it is
unverified. In the Poincare ball a point's radius stands for its depth in a hierarchy, and its direction stands for its
branch. If the failing routes form nested families, such an embedding might keep m15's small groups apart from the
large cloud beside them.

The two nearest geometry families differ from it:

- **j78 (diffusion maps)** builds a dense Gaussian kernel on the 174 failing routes, with a width each route sets from
  its 7th nearest failing route. It embeds the kernel's random walk in flat diffusion coordinates. A distance there says
  how easily the walk travels between two routes.
- **j86 (Grassmannian)** uses no graph. Each route is the subspace its frames span.
- **j133** reads only m15's window mean, as m15 does. It builds an unweighted neighbour graph on all 593 routes and fits
  the graph's hop order in the curved ball.

## Method

The script is `src/discovery/j133_hyperbolic.py`. The tests are in `tests/test_j133_hyperbolic.py` (6 pass). It uses
torch, numpy, scipy and sklearn and adds no dependency. The exact commands are in `commands.sh`.

- **Cache keys (checked on the file).** `results/savio/f2d-h21b/pool/cache-w50.npz` holds `route_id`, `meta`
  (`success`; 174 of 593 routes fail) and `driving_queries` (593, 3, 24, 896). Index 1 of axis 1 is the 50-frame window
  mean, and layer 8 is read.
- **Points.** These are m15's exact Ward input: standardise, PCA 32 on all 593 routes, scores standardised (j91's
  `m15_points`). The script stops unless Ward on them reproduces `m15-source.json` exactly.
- **Graph.** Each route is joined to its 10 nearest routes, and an edge exists if either route is among the other's 10.
  The graph reads no outcome.
- **Fit.** Dimension 5. Every ordered pair joined by a path is a positive in each epoch. For each positive, 20 routes
  are drawn as negatives, and a draw counts only if it is more hops away than the positive. The loss is Nickel and
  Kiela's ranking loss. Riemannian stochastic gradient descent scales each gradient by (1 − |x|²)²/4 and pulls any
  point that leaves the ball back to radius 1 − 1e-5. The fit runs 100 epochs at rate 10 (the first 10 at rate 1), in
  float64 on one CPU thread with torch seed 0. These settings were set on synthetic graphs, not on H21b.
- **Grouping.** Average linkage on the failing routes' pairwise Poincare distances (j133) or on the angle between their
  directions from the ball's centre (j134). The tree is cut on m15's schedule (cuts 2, 3, 5, then 6, 7, ... until 10
  distinct axes, largest first within a cut). The pool puts the source first, then whole-route L8, as m23 does.
- **Scoring.** As `results/h21/j123/commands.sh`: `sprint_score.py` on the pair manifest with `-sNN` stripped, 2,000
  pair replicates, rivals B3-behaviour (primary) and m23, rank-averaged by `score_views.py`.
