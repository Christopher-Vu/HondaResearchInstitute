# Citation audit round 23: NeurIPS mock paper, 2026-12-18

Scope: every citation sentence of `docs/mock-paper/neurips/main.tex` added or changed since the commit that round 20
audited (ca0448d). Reviews r26 to r30 and the orchestrator's count and D-series lines changed the paper in 12 commits,
60908512 to b7bbcf57. The round also checks the method attributions in
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md` rows j188 onward, as r21 and r22 did, and the build. Worker
branch `lw/20261218-212738-2699`, cloned at db1e9a6. **Line numbers refer to `main.tex` at db1e9a6.**

Status: done.

## Summary

- **One citation sentence changed since r20, and only by a line break** (L1712, `holm1979simple`, review r28's
  cdd8b87). The words did not change. The sentence after it was rewritten and now applies Holm's step levels. Both are
  **supported**. No `\citep` or `\citet` command was added or removed: at ca0448d and at db1e9a6 the paper has 39
  citation commands, 46 uses and 38 keys, and every key is in the bib file that the build reads.
- **Five other changed passages apply a cited method** (the pair bootstrap four times, Ward's linkage once). Each one
  matches the report it summarises and the way the paper's cited method section describes the method: **supported**.
  0 over-credits, 0 unsupported, 0 wrong.
- **Bib entries: 4 of 4 rechecked, correct** (Holm 1979 against OpenAlex; Efron 1979, Field and Welsh 2007, Ward 1963
  against Crossref). `holm1979simple` is **not** in `docs/paper/refs.bib`. Neither are 6 other keys. This is by design
  since r14: the mock paper builds from its own `docs/mock-paper/neurips/refs.bib`, whose header lists the 7 keys that
  are cited only there.
- **VARIANTS.md j188 onward: 1 over-credit left over from r22.** r22 corrected the j188 report, but not the j188 row,
  on whether the 2014 density-peak paper ranks centres by gamma. There is also 1 nit that is not an attribution (the
  "about sqrt(n)" gloss on Ward's split height). The other 8 attribution rows hold or are consistent. VARIANTS.md is
  outside this round's edit scope, so both are proposed, not applied.
- **Fix applied:** one comment in `docs/mock-paper/neurips/refs.bib` above `holm1979simple`. It records this recheck and
  that the r28 sentence now applies two step levels, which rest on Giacalone et al. 2018. No printed text changed.
- **Build:** 24 pages, 0 undefined references, 0 BibTeX warnings, 0 `[?]`/`??`, 0 overfull boxes and 4 underfull, the
  same as r30. Lines per page are the same as r30's "Now" column. The body ends and the References start on page 9. The
  `pdftotext -layout` text of the new build equals the committed PDF's text, so **no PDF is committed** (as in r20).

## Task 1: citation sentences changed since r20 (ca0448d to db1e9a6)

Method: `git blame -s ca0448d..HEAD -- main.tex` marks the 145 lines that changed after ca0448d. Of these, 1 printed line
holds a `\cite` (L1712). `git diff -U0 ca0448d HEAD` shows no removed line with a `\cite`. For each hunk, the nearest
citation line is checked: no other citation sentence is touched by an added or removed line. The table also lists the
changed printed passages that apply a method that the paper cites elsewhere, as r20 did.

| Location | Key | Claim | Evidence | Verdict |
|---|---|---|---|---|
| L1712 (cdd8b87, r28; line break only, words as at ca0448d) | `holm1979simple` | "Across lanes, the plan corrects the two lanes' H1 tests with Holm's method" | **OpenAlex W2121044470 abstract** (read 2026-12-18): "a simple and widely applicable multiple test procedure of the sequentially rejective type, i.e. hypotheses are rejected one at a tine until no further rejections can be done". Design: tag L1711 (`docs/prereg-closed-loop.md`, section 7) | **supported** |
| L1716-1719 (cdd8b87, r28; rewritten; no cite command, applies the L1712 citation) | `holm1979simple` (L1712) | "Lane T's p = 0.027 misses the first step's 0.025, so the procedure stops and neither H2 is tested. The 0.05 that `holm.json` lists for Lane P is the unreached second step's level; Lane P's p = 0.43 fails any level the correction could set" | **Giacalone et al. 2018**, BMC Med. Res. Methodol. 18:81 (PMC6054729, read via eutils 2026-12-18): "if the first p-value is greater than or equal to α/K, the procedure is stopped and no p-values are significant ... the second p-value is compared to α/(K-1)". With K = 2 and α = 0.05 the steps are 0.025 and 0.05, and 0.05 is the largest level the procedure sets. `results/closed-loop/holm.json`: T.H1_p 0.0270, T.H1_level 0.025, T.H1_passes false, T.H2_tested false; P.H1_p 0.428, P.H1_level 0.05, P.H2_tested false. "Neither H2 is tested" comes from the plan's gate (L811-812: "H2 says that A2 fails less than A3 and is tested only if H1 passes"), not from Holm | **supported** (step levels by a peer-reviewed secondary source; the primary text is still unread, so the r18 hedge stands) |
| L1204-1212 (3a26e8f, 07f2087, b2f2c58, cc36e7f) | pair bootstrap, `efron1979bootstrap`, `field2007bootstrapping` (L447) | the D21 lead's interval with the groups held fixed, [−0.012, 0.056], widening to [−0.103, 0.045] with refitting; delay [0.014, 0.059], or [0.001, 0.078] with refitting | `results/h21/h27-m15-vs-m23-ci/report.md:13`: "a 95% pair-bootstrap interval"; `results/h21/h27-m15-vs-m23-refit/report.md:29`: "refit beside D23's fixed axes (bootstrap seed 0, the same 2,000 draws)". L447-449 says that the paper's main intervals hold the axes fixed, and the new text names the refit as a separate interval | **supported** |
| L1909-1921 (3a26e8f, 2360e98, cdd8b87, cc36e7f) | pair bootstrap (L447) | crash-type nulls: +0.081 [0.036, 0.121] falls to −0.008 [−0.033, 0.012]; m23 [−0.79, 0.90]; +0.064 [−0.022, 0.128]; +0.013 [−0.015, 0.042] | `results/h21/failure-type-null/report.md:41`: "Intervals come from 2,000 pair-bootstrap draws (stripped pair key, prereg A1)"; `results/h21/failure-type-null-pairs/report.md:75` (the same bootstrap) | **supported** |
| L1562-1566 (54399b6) | pair bootstrap (L447) | "On top-10, j138 is above at the point (0.432 against 0.395; interval includes 0)" | `results/h21/j138/report.md:116`: 0.432, "+0.037 [−0.001, +0.327]" against m23, in the pair-bootstrap column | **supported** |
| L634-636 (6090851) | Ward, `ward1963hierarchical` (L332) | "the best of 300 random cuts of its own activation space" | `results/h21/best-of-n-null/report.md:9-10`: "null B (Ward on random projections of m15's space)" | **supported**; the cuts are Ward cuts, the linkage cited at L332 |
| L372-374 (54399b6; `\mbox` only) | Jaccard, `jaccard1912distribution` (L438) | top-10 best match "the best Jaccard among a row's first 10 distinct axes" | unchanged wording; r29 added `\mbox` around the date and tag | not a changed claim |

Counts: 1 citation sentence changed (a line break), 0 added, 0 removed. 6 passages checked in all: 6 supported,
0 over-credits, 0 unsupported, 0 wrong.

## Task 2: bib entries of the keys these passages rely on

| Key | Entry (`docs/mock-paper/neurips/refs.bib`) | Record read 2026-12-18 | In `docs/paper/refs.bib` | Verdict |
|---|---|---|---|---|
| `holm1979simple` | Holm, Sture; "A Simple Sequentially Rejective Multiple Test Procedure"; Scandinavian Journal of Statistics 6(2):65-70, 1979 | OpenAlex W2121044470: same title, "Sture Holm", 1979, volume 6, pp. 65-70, Scandinavian Journal of Statistics (Wiley); closed, no repository full text; issue 2 not in the record (it rests on Wikidata and Giacalone et al.'s reference 26, as the entry's comment says) | no (by design, r14) | **correct** |
| `efron1979bootstrap` | Efron, Bradley; "Bootstrap Methods: Another Look at the Jackknife"; Annals of Statistics 7(1):1-26, 1979; DOI 10.1214/aos/1176344552 | Crossref: same title, "B. Efron", The Annals of Statistics 7(1), 1-26, 1979 | yes | **correct** |
| `field2007bootstrapping` | Field, C. A. and Welsh, A. H.; "Bootstrapping Clustered Data"; JRSS B 69(3):369-390, 2007; DOI 10.1111/j.1467-9868.2007.00593.x | Crossref: same title, "C. A. Field", "A. H. Welsh", JRSS Series B: Statistical Methodology 69(3), 369-390, 2007 | no (by design, r14) | **correct** |
| `ward1963hierarchical` | Ward, Joe H.; "Hierarchical Grouping to Optimize an Objective Function"; JASA 58(301):236-244, 1963; DOI 10.1080/01621459.1963.10500845 | Crossref: same title, "Joe H. Ward", Journal of the American Statistical Association 58(301), 236-244, 1963 | yes | **correct** |

Key presence for the whole paper: all 38 cited keys are in `docs/mock-paper/neurips/refs.bib`. 7 are absent from
`docs/paper/refs.bib`: `davison1997bootstrap`, `efron1987better`, `efron1993introduction`, `field2007bootstrapping`,
`gerstenecker2025plant2`, `holm1979simple`, `jaccard1912distribution`. This is the list in the mock bib's header (r14).
`docs/paper/` is read-only for this round, so nothing changes there.

Neither `upstream-99p/docs/CITATION_AUDIT.md` nor `docs/step0-trackA-findings.md` mentions Holm, the bootstrap, Ward or
Jaccard (`grep -i`, 0 matches). For these keys, the evidence ledger is each entry's comment in the mock bib, rounds r9 to
r18, and this round.

## Task 3: VARIANTS.md rows j188 onward (L2977-3021)

`git log` shows two later edits to this range: e4b8d4a (r22's corrections) and b7bbcf5 (dates 2026-12-15 changed to
2026-12-14 only). Every attribution in the range:

| Row, item | Attribution | Evidence | Verdict |
|---|---|---|---|
| j188, "No density-peak row" | Rodriguez and Laio 2014, Science 344:1492-1496: density rho, separation delta to the nearest denser route, each route points to it | r22: Crossref record; OpenAlex abstract ("cluster centers are characterized by a higher density than their neighbors and by a relatively large distance from points with higher densities"); Shan et al. 2022 for delta and the assignment | **supported** (record verified; method partly verified, as r22) |
| j188, same sentence | "the centres are the routes with the largest gamma = rho x delta", inside the sentence credited to Rodriguez and Laio 2014 | r22: Shan et al. 2022 says that the original picks centres on the decision graph and credits automatic choice by rho·delta to later work. d'Errico, Facco, Laio and Rodriguez 2021 rank by γ = ρ·δ in "the standard DP method". r22 put this into `results/h21/j188/report.md:27-28` ("ranking them by gamma is how its authors ran it in a later comparison"), but not into this row. Rechecked today: Zuo and Hou (arXiv 2207.01178, ar5iv) describe sorting by γ_i = ρ_i × δ_i as an alternative for when the decision graph fails ("Instead, we can sort all the data points by γ"), without crediting the 2014 paper for it. The SISSA repository record (iris.sissa.it) answered 403 and was not retried | **over-credits** (unverified for the 2014 paper; the report already carries the correction, the row does not) |
| j188, same item | DPC-KNN, Du, Ding and Jia 2016, KBS 99:135-145, "replaced the 2014 cutoff count by a k-nearest-neighbour density, but DPC-KNN's formula is not the 1 / d_k used here" | r22 (Crossref record; Shan et al. 2022; Zeng et al. 2022) | **supported** (partly verified, as r22) |
| j188, same item | HDBSCAN (j15, m03) "keep the most stable clusters of a single-linkage tree" | hdbscan documentation, "How HDBSCAN Works" (read 2026-12-18): "The core of the clustering algorithm is single linkage clustering"; steps "Transform the space according to the density/sparsity. Build the minimum spanning tree ... Extract the stable clusters from the condensed tree" | **consistent**. The tree is single linkage on the transformed (mutual reachability) distance, not on the raw distance |
| j188, same item | OPTICS xi (j98, j99) "cuts valleys of a reachability plot" | scikit-learn user guide, OPTICS (read 2026-12-18): "The default cluster extraction with OPTICS looks at the steep slopes within the graph to find clusters, and the user can define what counts as a steep slope using the parameter xi" | **consistent** |
| j188, "Why it could keep small groups" | "Ward splits two groups at a height of sqrt(2 n_a n_b / (n_a + n_b)) times the distance between their means" | **measured here**: scipy `linkage(..., 'ward')` top merge height equals the formula to 6 decimals in 5 planted cases (n_a, n_b = 4/30, 4/100, 7/9, 1/1, 20/150) | **holds** (not a citation) |
| j188, same item | "so a group of 4 routes must lie about sqrt(n) times further out than a large group to be split at the same cut" | Arithmetic from the formula: against a much larger rest, a 4-route group's factor tends to sqrt(8) and a group of n's to sqrt(2n), so the distance ratio is about sqrt(n/4) = sqrt(n)/2 (and sqrt(n/8) when the large group and the rest are equal). n is not defined in the sentence | **nit** (it grows as sqrt(n) as stated, but the constant is 2 to 3 times off; not an attribution) |
| j188, "Synthetic check" | the Gaussian-kernel density "was called the original paper's density, whose main form is a cutoff count, while its authors later ran it with an exponential kernel at this width" | r22 (Shan et al. eq. 1; d'Errico et al.) | **supported** (partly verified, as r22) |
| j193, "Recipe" | the relative lifetime "is not HDBSCAN's cluster stability ... nor a topological persistence"; the log-height identity | r22 (hdbscan documentation; Otter et al. 2017; the identity) | **holds** (as r22) |
| j194 | Hennig 2007, Computational Statistics and Data Analysis 52:258-271; cluster-wise stability as the mean best Jaccard over resamples | r22 (Crossref record; `clusterboot` documentation by the author) | **supported** (record verified; method partly verified, as r22) |

j189's row and the two stop lines name no outside work beyond j188's.

## Proposed fixes

1. **Applied.** `docs/mock-paper/neurips/refs.bib`, above `holm1979simple`: a five-line comment records this recheck
   (OpenAlex record unchanged, closed). It says that r28's sentence now applies the first and second step levels and
   that both rest on the Giacalone et al. 2018 quote. The comment is not printed.
2. **Proposed, not applied (outside `docs/mock-paper/neurips/`), for the owner of the j188 row.** In `VARIANTS.md`'s j188
   "No density-peak row" item, after "the centres are the routes with the largest gamma = rho x delta", add: "(ranking
   centres by gamma is how the 2014 paper's authors ran it in a later comparison; whether the 2014 paper itself defines
   gamma is unverified, `results/h21/cite-audit-methods-20261214-r22.md`)". This brings the row in line with
   `results/h21/j188/report.md:27-28`. No rule or number changes.
3. **Proposed, nit, not applied.** In the same row's "Why" item and at `results/h21/j188/report.md:34-35`, "about
   sqrt(n) times further out than a large group" could read "further out by a factor that grows as the square root of
   the large group's size (about sqrt(n)/2 against a much larger rest)". This is a pre-registered reason in a stopped
   family. No score depends on it, so changing it is the owner's choice.

## Build gate

`tectonic -X compile docs/mock-paper/neurips/main.tex --outdir <scratch> --keep-logs`, exit 0, before (base, db1e9a6)
and after the refs.bib comment. Lines are nonblank lines of `pdftotext -layout` per page, as r29 and r30 counted them.

| Check | r30 "Now" | base (db1e9a6) | after the fix |
|---|---|---|---|
| Pages | 24 | 24 | 24 |
| "undefined" lines in `main.log` | 0 | 0 | 0 |
| BibTeX warnings (`main.blg`) | 0 | 0 | 0 |
| `[?]` or `??` in `pdftotext` | 0 | 0 | 0 |
| Overfull boxes | 0 | 0 | 0 |
| Underfull warnings | 4 | 4 | 4 |
| Body ends / References start on page | 9 / 9 | 9 / 9 | 9 / 9 |
| Lines, pages 1-9 | 44 52 54 55 50 55 53 56 52 | identical | identical |
| Lines, pages 10-24 | 50 51 53 51 56 55 54 57 56 51 58 56 50 54 47 | identical | identical |

The `pdftotext -layout` text of the base build, of the build after the fix and of the committed
`mock-paper-neurips.pdf` are byte-identical (`cmp`). The PDF files differ only in metadata. The printed text did not
change, so the PDF was not copied, as in r20. r30 copied its PDF because its printed text changed.

## Still open

From this round:
- Rodriguez and Laio 2014: whether the 2014 paper defines gamma (r22's open item, still unverified). The SISSA record
  answered 403; the Science body is closed. A person with the PDF closes this and fix 2 above.
- Fixes 2 and 3 above, for the j188 owner.

Carried unchanged from r22's single list (`results/h21/cite-audit-methods-20261214-r22.md`, "Still open, carried from
r19 to r22 in one place"): Holm 1979, Efron 1987 and Davison and Hinkley 1997 primaries (unreachable, keep hedged); the
unread primary bodies of Du et al., Hennig, Webber and Zbilut, Bandt and Pompe, Perronnin et al., Gretton et al., Jegou
et al., and Arandjelovic and Zisserman; j194's Wall axis stability under fpc's guide; j143's and j133's wording;
`docs/paper/refs.bib` (Chris); the checklist licence sentence; Cochran; `freeze-rule/report.md:20`; the replay route list;
r13 item 4. Concern 161 (seed 29's GPU) was closed in r27 by 49efeed.

## Commands

Clone `~/autoresearch-local/wt/20261218-212738-2699` at db1e9a6. Scratch: `$TMPDIR/c23` (`/tmp/claude-501/c23`); the gate
script is `$TMPDIR/c23tools/gate.sh`. Text extraction ran with `python3 -I`.

```bash
UA='cite-check/1.0 (generic)'
# Task 1
git log --oneline ca0448d..HEAD -- docs/mock-paper/neurips/                     # 12 commits, 6090851 .. b7bbcf5
git diff --stat ca0448d HEAD -- docs/mock-paper/neurips/ docs/paper/refs.bib     # main.tex and the PDF only
git diff -U0 ca0448d HEAD -- docs/mock-paper/neurips/main.tex | grep -n '\\cite'   # the L1712 rewrap only
git diff -U0 ca0448d HEAD -- docs/mock-paper/neurips/main.tex | grep '^@@'         # hunks against citation lines
git blame -s ca0448d..HEAD -- docs/mock-paper/neurips/main.tex | grep -v '^\^'    # 145 changed lines
grep -n '\\cite' docs/mock-paper/neurips/main.tex | grep -v '^[0-9]*:\s*%'
for rev in ca0448d HEAD; do git show $rev:./main.tex | grep -v '^\s*%' | grep -o '\\cite[pt]\?{[^}]*}' ...; done  # 39/46/38 both
comm -23 keys.txt paperkeys.txt                                                  # 7 keys not in docs/paper/refs.bib
cat results/closed-loop/holm.json
grep -n -i -E 'pair[- ]bootstrap|2,000|ward|random projection' results/h21/{h27-m15-vs-m23-ci,h27-m15-vs-m23-refit,best-of-n-null,failure-type-null,failure-type-null-pairs,j138}/report.md
grep -n -i -E 'holm|bootstrap|ward|jaccard' upstream-99p/docs/CITATION_AUDIT.md docs/step0-trackA-findings.md   # 0
# Task 2 (one request each)
curl -s -A "$UA" "https://api.openalex.org/works/W2121044470?select=title,publication_year,authorships,biblio,primary_location,open_access,abstract_inverted_index"
curl -s -A "$UA" "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=6054729&retmode=xml"
for d in 10.1214/aos/1176344552 10.1111/j.1467-9868.2007.00593.x 10.1080/01621459.1963.10500845; do
  curl -s -A "$UA" "https://api.crossref.org/works/$d"; done
# Task 3
git log --oneline -8 -- docs/research/experiments/f2d-dev-simlingo/VARIANTS.md; git show b7bbcf5 -- <VARIANTS.md>
sed -n 2977,3021p docs/research/experiments/f2d-dev-simlingo/VARIANTS.md; sed -n 20,34p results/h21/j188/report.md
python -I -c "...scipy linkage ward top height against sqrt(2 na nb/(na+nb)) |ca - cb|, 5 cases..."   # equal to 6 dp
curl -s -L -A "$UA" https://hdbscan.readthedocs.io/en/latest/how_hdbscan_works.html
curl -s -L -A "$UA" https://scikit-learn.org/stable/modules/clustering.html
WebSearch: Rodriguez Laio 2014 gamma sorted in decreasing order                    # no primary passage
curl -s -L -A "$UA" https://ar5iv.labs.arxiv.org/html/2207.01178; curl -s "https://export.arxiv.org/api/query?id_list=2207.01178"
WebFetch https://iris.sissa.it/handle/20.500.11767/14183                           # 403; stopped
# Fix and build
# edit: refs.bib comment above @article{holm1979simple}
tectonic -X compile docs/mock-paper/neurips/main.tex --outdir $TMPDIR/c23/base --keep-logs   # before the edit
tectonic -X compile docs/mock-paper/neurips/main.tex --outdir $TMPDIR/c23/new --keep-logs    # after
bash $TMPDIR/c23tools/gate.sh <dir>      # pages, undefined, BibTeX warnings, overfull/underfull, ??, lines per page
pdftotext -layout docs/mock-paper/neurips/mock-paper-neurips.pdf committed.txt; cmp committed.txt base/main.txt; cmp new/main.txt base/main.txt
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
# no Python or test file touched, so pytest was not run on touched files
```
