# Best-of-N null for the H21b method search (report)

**Post hoc, descriptive, dev data only (D16).** Protocol `protocol.md` (committed first, 27c8cc5); code `run.py` and
`test_run.py` (0345644); outputs `null.json`, `draws.npz`, `run.log`. Every number below is **measured** on the H21b
pool (SimLingo seeds 24-26, 593 routes, 174 failing, 100 pairs) unless marked otherwise.

## Answer under the locked rule

**Headline (m23, rank-averaged, N = 300): "ordinary for a best-of-300".** m23 scores 0.2884. Under null B (Ward on
random projections of m15's space) the best of 300 draws has median 0.346, Monte Carlo interval [0.346, 0.346], so m23
is below lo(q50). The pair-bootstrap check does not qualify it: under null B, m23_b minus the best-of-300 median_b is
[−0.290, −0.006], which excludes 0 (m23_b above the median in 0 of 2,000 pair draws).

The same rule at the other sizes (descriptive):

| N | reading | what sets it | pair-bootstrap qualifier |
|---|---|---|---|
| 1 | unusual | above hi(q95) of both nulls: A 0.221, B 0.288 (m23 0.2884, a 0.0004 margin over B) | **not stable under pair resampling**: m23_b − q95_b is [−0.042, +0.198] (A) and [−0.056, +0.033] (B) |
| 5 | inconclusive | above B's lo(q50) 0.251, below B's hi(q95) 0.318 | none (rule adds none) |
| 53 | ordinary | below B's lo(q50) 0.313 | **not stable under pair resampling**: m23_b − q50_b under B is [−0.194, +0.001] |
| 300 | ordinary | below B's lo(q50) 0.346 | stable: [−0.290, −0.006] under B |

The orchestrator's quick read (N = 1 unusual, 5 inconclusive, 53 and 300 ordinary) matches these labels; the N = 1
and N = 53 labels carry the instability qualifier above. The rule does not say which null's pair-bootstrap interval to
check; this report checks the null or nulls that set the reading (both for "unusual", B for "ordinary").

**The two nulls disagree sharply, and that is the main fact.** No size-matched random relabelling of m15's groups
(null A) reaches m23: 0 of 20,000 single draws, maximum 0.280, best-of-300 95th percentile 0.256. Spatially coherent
groups from random projections of m15's own space (null B) reach or beat m23 in 4.6% of single draws (927 of 20,000;
maximum 0.360). So m23's score is far above what its group-size profile gives by chance, but not above what the best
of about 15 or more label-free Ward cuts of the same space typically gives: by the closed form, m23 sits at null B's
best-of-N median when N ≈ 15 (computed from the single-draw share 0.04635).

**Lead over B3-behaviour.** B3-behaviour is one fixed grouping (0.1157 rank-averaged, 0.1523 top-10), so a lead is
the score minus that constant and every placement is the same for score and lead. m23's lead is +0.173 rank-averaged
and +0.242 top-10. The best of 300 null draws reaches a median lead of +0.134 (A) and +0.230 (B) rank-averaged, and
+0.171 (A) and +0.290 (B) top-10.

## Null quantiles (best of N, resampled; Monte Carlo 95% interval in brackets)

Primary, rank-averaged best match over k = 1..10:

| N | null A median [MC] | null A 90th | null A 95th [MC] | null B median [MC] | null B 90th | null B 95th [MC] | lead at A / B median | lead at A / B 95th |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.200 [0.200, 0.200] | 0.213 | 0.219 [0.217, 0.221] | 0.197 [0.196, 0.197] | 0.264 | 0.287 [0.285, 0.288] | 0.084 / 0.081 | 0.103 / 0.171 |
| 5 | 0.207 [0.206, 0.207] | 0.224 | 0.227 [0.226, 0.227] | 0.253 [0.251, 0.254] | 0.312 | 0.316 [0.314, 0.318] | 0.091 / 0.137 | 0.111 / 0.200 |
| 53 | 0.226 [0.226, 0.226] | 0.250 | 0.251 [0.250, 0.254] | 0.314 [0.313, 0.315] | 0.346 | 0.347 [0.347, 0.349] | 0.110 / 0.198 | 0.135 / 0.231 |
| 300 | 0.250 [0.249, 0.250] | 0.255 | 0.256 [0.254, 0.265] | 0.346 [0.346, 0.346] | 0.349 | 0.352 [0.349, 0.352] | 0.134 / 0.230 | 0.141 / 0.236 |

Secondary, top-10 best match (reported, never read by the rule):

| N | null A median [MC] | null A 90th | null A 95th [MC] | null B median [MC] | null B 90th | null B 95th [MC] | lead at A / B median | lead at A / B 95th |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.269 [0.269, 0.269] | 0.291 | 0.294 [0.294, 0.294] | 0.293 [0.292, 0.294] | 0.395 | 0.395 [0.395, 0.395] | 0.117 / 0.141 | 0.142 / 0.242 |
| 5 | 0.285 [0.285, 0.285] | 0.300 | 0.307 [0.307, 0.307] | 0.368 [0.366, 0.368] | 0.432 | 0.432 [0.432, 0.432] | 0.133 / 0.215 | 0.155 / 0.279 |
| 53 | 0.307 [0.307, 0.307] | 0.323 | 0.323 [0.323, 0.346] | 0.432 [0.432, 0.432] | 0.443 | 0.448 [0.445, 0.452] | 0.155 / 0.279 | 0.171 / 0.296 |
| 300 | 0.323 [0.323, 0.323] | 0.346 | 0.349 [0.346, 0.349] | 0.442 [0.439, 0.444] | 0.454 | 0.461 [0.453, 0.479] | 0.171 / 0.290 | 0.197 / 0.308 |

Single draws (N = 1 is the single-draw distribution): null A mean 0.202, sd 0.007; null B mean 0.209, sd 0.035.
Null B's median rises with the projection size k: 0.188, 0.191, 0.195, 0.204 and 0.220 for k = 2, 4, 8, 16 and 32.
Top-10 is discrete: 11.0% of null B single draws (2,209 of 20,000) score at or above m23's top-10 0.3946, and the same values (0.3946,
0.4317) recur as quantiles. Why the same axes recur is **unverified**; a likely cause is that many projections keep
m15's small source axes, but this was not checked.

## Rows placed

Tail = the share of best-of-N maxima at or above the row's rank-averaged score (ties count against the row). Family
best = the highest printed rank-averaged row of each `VARIANTS.md` section "Exploratory, H21b pool, laptop jNN+" from
j40 to j123 (`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`, row line cited; "tried" counts rows with a
printed rank-averaged figure). Gate G4: all 26 family-best rows rescore to their printed figures within 5e-4.

| row | VARIANTS.md (section, row line) | rank-averaged | lead over B3-behaviour | top-10 | tail A, N = 1 / 5 / 53 / 300 | tail B, N = 1 / 5 / 53 / 300 | reading N = 1 / 5 / 53 / 300 |
|---|---|---|---|---|---|---|---|
| m23 | `results/h21/h21b/axes/` | 0.2884 | +0.1727 | 0.3946 | 0.000 / 0.000 / 0.000 / 0.000 | 0.047 / 0.212 / 0.919 / 1.000 | unusual / inconclusive / ordinary / ordinary |
| m40 | `results/h21/h21b/axes/` | 0.1992 | +0.0834 | 0.3102 | 0.642 / 0.994 / 1.000 / 1.000 | 0.459 / 0.953 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| j09 | `results/h21/h21b/axes/` | 0.1871 | +0.0714 | 0.2983 | 1.000 / 1.000 / 1.000 / 1.000 | 0.712 / 0.998 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| B3-behaviour | `results/h21/h21b/axes/` | 0.1157 | +0.0000 | 0.1523 | 1.000 / 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| B3-infraction | `results/h21/h21b/axes/` | 0.2523 | +0.1366 | 0.2869 | 0.001 / 0.004 / 0.044 / 0.225 | 0.129 / 0.504 / 0.999 / 1.000 | inconclusive / inconclusive / ordinary / ordinary |
| j40 | j40+ (untitled), 2 tried; line 1547 | 0.2010 | +0.0852 | 0.2692 | 0.351 / 0.885 / 1.000 / 1.000 | 0.429 / 0.939 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j42 | j42+ change-point windows, 3 tried; line 1578 | 0.2443 | +0.1286 | 0.3298 | 0.004 / 0.018 / 0.169 / 0.651 | 0.152 / 0.565 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j47 | j45+ sparse subspace clustering, 3 tried; line 1629 | 0.2031 | +0.0874 | 0.2692 | 0.194 / 0.658 / 1.000 / 1.000 | 0.398 / 0.920 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j48 | j48+ archetypal analysis, 3 tried; line 1677 | 0.2416 | +0.1258 | 0.3106 | 0.004 / 0.018 / 0.169 / 0.651 | 0.161 / 0.589 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j51 | j51+ distances between frame distributions, 2 tried; line 1730 | 0.2634 | +0.1477 | 0.4317 | 0.000 / 0.000 / 0.006 / 0.030 | 0.101 / 0.416 / 0.996 / 1.000 | inconclusive / inconclusive / ordinary / ordinary |
| j53 | j53+ DTW frame trajectories, 3 tried; line 1782 | 0.2634 | +0.1477 | 0.4317 | 0.000 / 0.000 / 0.006 / 0.030 | 0.101 / 0.416 / 0.996 / 1.000 | inconclusive / inconclusive / ordinary / ordinary |
| j56 | j56+ linear frame dynamics (DMD), 3 tried; line 1844 | 0.1981 | +0.0823 | 0.2692 | 0.827 / 1.000 / 1.000 / 1.000 | 0.479 / 0.961 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| j60 | j59+ persistent homology of frame clouds, 3 tried; line 1904 | 0.2064 | +0.0907 | 0.2904 | 0.133 / 0.503 / 0.999 / 1.000 | 0.358 / 0.891 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j63 | j62+ path signatures of frame trajectories, 3 tried; line 1971 | 0.2001 | +0.0843 | 0.2703 | 0.459 / 0.954 / 1.000 / 1.000 | 0.445 / 0.947 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j66 | j65+ biclustering of failing routes and components, 2 tried; line 2031 | 0.2491 | +0.1334 | 0.3576 | 0.003 / 0.016 / 0.154 / 0.612 | 0.137 / 0.527 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j68 | j67+ community detection on a mutual nearest-neighbour graph, 2 tried; line 2089 | 0.2378 | +0.1221 | 0.4317 | 0.004 / 0.018 / 0.174 / 0.661 | 0.176 / 0.625 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j70 | j69+ independent component analysis, 2 tried; line 2148 | 0.2366 | +0.1209 | 0.4003 | 0.004 / 0.019 / 0.182 / 0.681 | 0.181 / 0.636 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j71 | j71+ temporal motifs, 2 tried; line 2210 | 0.1688 | +0.0531 | 0.2698 | 1.000 / 1.000 / 1.000 / 1.000 | 0.989 / 1.000 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| j74 | j74+ CP tensor decomposition, 2 tried; line 2268 | 0.2094 | +0.0936 | 0.3132 | 0.112 / 0.443 / 0.998 / 1.000 | 0.327 / 0.863 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j76 | j76+ slow feature analysis, 2 tried; line 2328 | 0.1858 | +0.0701 | 0.3001 | 1.000 / 1.000 / 1.000 / 1.000 | 0.744 / 0.999 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| j78 | j78+ self-tuning diffusion maps, 2 tried; line 2397 | 0.2034 | +0.0877 | 0.2862 | 0.182 / 0.631 / 1.000 / 1.000 | 0.393 / 0.917 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j85 | j83+ log-Euclidean SPD frame covariance, 2 tried; line 2461 | 0.1892 | +0.0735 | 0.2909 | 1.000 / 1.000 / 1.000 / 1.000 | 0.658 / 0.995 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| j86 | j86+ Grassmannian frame subspaces, 2 tried; line 2528 | 0.1869 | +0.0712 | 0.2849 | 1.000 / 1.000 / 1.000 / 1.000 | 0.716 / 0.998 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| j92 | j91+ affinity propagation exemplar clustering, 2 tried; line 2594 | 0.2464 | +0.1306 | 0.3946 | 0.004 / 0.018 / 0.169 / 0.651 | 0.144 / 0.546 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j94 | j93+ isolation-tree mass dissimilarity, 2 tried; line 2663 | 0.2638 | +0.1481 | 0.3946 | 0.000 / 0.000 / 0.006 / 0.030 | 0.099 / 0.410 / 0.996 / 1.000 | inconclusive / inconclusive / ordinary / ordinary |
| j98 | j98+ OPTICS xi reachability clustering, 2 tried; line 2678 | 0.1944 | +0.0787 | 0.2692 | 0.999 / 1.000 / 1.000 / 1.000 | 0.547 / 0.980 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| j104 | j103+ multi-scale Haar wavelet energy of frame trajectories, 2 tried; line 2695 | 0.2005 | +0.0848 | 0.2951 | 0.429 / 0.940 / 1.000 / 1.000 | 0.436 / 0.943 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j109 | j108+ topic model over quantised frames, 2 tried; line 2711 | 0.1772 | +0.0615 | 0.2687 | 1.000 / 1.000 / 1.000 / 1.000 | 0.900 / 1.000 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| j114 | j113+ similarity network fusion across four layers, 2 tried; line 2727 | 0.1925 | +0.0768 | 0.3082 | 1.000 / 1.000 / 1.000 / 1.000 | 0.585 / 0.987 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |
| j118 | j118+ vision-coupled canonical variates of L8 (regularised CCA), 1 tried; line 2742 | 0.2116 | +0.0959 | 0.3079 | 0.106 / 0.424 / 0.997 / 1.000 | 0.305 / 0.840 / 1.000 / 1.000 | inconclusive / ordinary / ordinary / ordinary |
| j123 | j123+ agglomerative information bottleneck over quantised frames, 2 tried; line 2757 | 0.1741 | +0.0584 | 0.2739 | 1.000 / 1.000 / 1.000 / 1.000 | 0.940 / 1.000 / 1.000 / 1.000 | ordinary / ordinary / ordinary / ordinary |

No row other than m23 reads "unusual" at any N, and no row reads anything but "ordinary" at N = 53 or 300. Three
family bests (j51, j53, j94, all near 0.263) are "inconclusive" at N = 5; every other family best is "ordinary" by
N = 5. On top-10 (secondary), j51, j53, j68 and j70 read "unusual" at N = 1, because their 0.4317 or 0.4003 clears
null B's single-draw 95th percentile, 0.3946, whose interval has zero width.

**Added after the protocol (outside the locked row set).** `VARIANTS.md` gained two families after the run: j138+
(best j139, 0.2883 rank-averaged, 0.3946 top-10; row line 2776) and j128+ (best j128, 0.1853, 0.2897; line 2790). A
rerun of the committed `run.py` places them against the same draws: j139 reads like m23 (unusual / inconclusive /
ordinary / ordinary) and j128 reads ordinary at every N.

## How the outputs were checked

- The run stopped at the usage limit of the worker that wrote it; its outputs were copied from that worker's scratch
  folder. `run.log` records gates G1-G4 passing and the settings; `null.json` records the seeds.
- A full rerun of the committed `run.py` (47 s on the laptop) gave a byte-identical `draws.npz` (SHA-256
  `c51b9a6a…`) and a `null.json` equal to the saved one once j128 and j139 are removed (they exist only because
  `VARIANTS.md` grew).
- Recomputed from `draws.npz` with separate code: closed-form best-of-N quantiles (maximum difference 0), resampled
  quantiles replayed exactly from seeds `[3, null, N]`, Monte Carlo intervals replayed exactly from seeds
  `[4, null, 0]`, closed-form tail shares to 1e-12, and every reading.

**Protocol deviation.** The protocol names the Monte Carlo seed `default_rng([4, null])`; `run.py` uses
`default_rng([4, null, metric])`, with metric 0 for rank-averaged and 1 for top-10. Only the seed label differs.

## Limits

- **Correlated tries.** Real tries share m15's space, layer 8 and whole-route L8, and many change one thing from the
  try before. Best-of-N from independent draws is an upper bound on the chance maximum for correlated tries, which
  biases the reading **towards "ordinary"**. The headline is "ordinary", so this matters: it holds only if the ~300
  tries act like more than about 15 independent draws from null B (the N at which m23 meets the null B median).
- **Real tries are not null draws.** Null B is label-free, but it lives in m15's activation space, which carries
  signal; "ordinary" means m23 is what picking the best of many cuts of that space gives, not that the space is
  uninformative. Null A says the group-size profile alone does not explain m23.
- **The pool built the nulls.** Null A copies m15's size profile and null B uses m15's PCA space, both fitted on this
  pool, where m23 was selected. Null B contains m15 itself at the identity projection (gate G2).
- **One pool, one model** (SimLingo H21b), in-sample for every row. Seed copies of a pair fail together
  (`results/h21/seed-repeat-inflation/report.md`); the pair bootstrap keeps them together, and m23's intervals are
  wide (under null A, m23_b minus the best-of-300 median_b spans [−0.112, +0.151]).
- **Tail resolution.** Best-of-300 upper quantiles rest on the top few of 20,000 draws (null A 95th percentile
  interval [0.254, 0.265]).

## Commands

    git merge origin/lw/20261212-193636-12063
    cp /Users/yanzihao/autoresearch-local/wip/20261212-193636-12063/{draws.npz,null.json,run.log} results/h21/best-of-n-null/
    export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/best-of-n-null/run.py --output $TMPDIR/bon/null.json
    PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q results/h21/best-of-n-null/test_run.py
    PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
