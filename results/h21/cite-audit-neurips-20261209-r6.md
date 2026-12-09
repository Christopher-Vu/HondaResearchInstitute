# Citation audit round 6: NeurIPS mock paper, statistical methods, 2026-12-09

Scope: the statistical and clustering methods in `docs/mock-paper/neurips/main.tex` (base ced840f). Rounds 1-5 settled
Efron 1979 (pair bootstrap), Ward 1963 and Holm 1979; they were not re-read. Line numbers are after this round's edits.

## Summary

- Four methods were uncited and a reviewer would expect a source: percentile intervals, BCa intervals, basic
  intervals, and the cluster bootstrap (resampling pairs, not routes). Each now has a verified source and a `\citep`.
- Clopper-Pearson intervals and the sub-pool coverage test are **not in main.tex**. They appear only in
  `results/h21/interval-calibration/`. Both sources were verified, but nothing was added, because there is no sentence
  to cite them from. Ready entries are below for whoever writes that text.
- Measured after the fix (comment lines excluded): 42 key uses, 37 distinct keys, 37 bib entries, 0 missing, 0 uncited.

## Methods in main.tex

| Method | Used where (line) | Before | Now | Verified how |
|---|---|---|---|---|
| Pair bootstrap (Efron's bootstrap) | L371 first methods use (also L70 abstract, L132 overview, L402, L1003, L1179) | `efron1979bootstrap` (settled, R4) | unchanged | settled |
| Cluster bootstrap (resample pairs as clusters) | L371; route-cluster bootstrap L774, L788, L1354 | uncited | `field2007bootstrapping` added at L371 | Crossref + OpenAlex + abstract (below) |
| Percentile interval | L619 | uncited | `efron1993introduction` | Crossref book and chapter 13 record, OpenAlex |
| BCa interval | L624 | uncited | `efron1987better` | Crossref + OpenAlex; attribution from Wikipedia (secondary) |
| Basic (reverse percentile) interval | L625 | uncited | `davison1997bootstrap` | Crossref book and chapter 5 record, OpenAlex; name from R `boot.ci` help |
| Ward hierarchical clustering | L286 | `ward1963hierarchical` (settled) | unchanged | settled |
| Holm correction | L775, L1231 | `holm1979simple` (settled, R5) | unchanged | settled |
| Jaccard overlap | L361-363 | uncited | unchanged | not looked up; see open item 3 |
| 67-pair draws without replacement and the finite-population factor | L587-595 | uncited | unchanged | see open item 2 |
| One-sided bootstrap p-value, route-cluster bootstrap test | L774, L797 | uncited | covered by the L371 cluster citation | — |
| Clopper-Pearson interval | not in main.tex | — | not added | verified, open item 1 |
| Subsampling (Politis and Romano) | not in main.tex as a coverage test | — | not added | verified, open items 1-2 |
| Spearman, Kendall, permutation tests | not used | — | — | — |

The `\citep` for the cluster bootstrap goes at L371, which is the first use of a cluster bootstrap. The route-cluster
bootstrap at L774 is the same method on another unit, so it is not cited a second time.

## Sources (all fetched 2026-12-09)

### Efron 1987, BCa

Bradley Efron, "Better Bootstrap Confidence Intervals", *Journal of the American Statistical Association*
82(397):171-185, 1987, DOI 10.1080/01621459.1987.10478410.

- Crossref https://api.crossref.org/works/10.1080/01621459.1987.10478410: title, author, journal, 82, 397, 171-185,
  1987-03.
- OpenAlex https://api.openalex.org/works/W2126728600: same fields. The abstract mentions "bias corrections" and
  "second-order correctness". It does not contain the letters "BCa".
- That this paper introduced BCa: Wikipedia, https://en.wikipedia.org/w/index.php?title=Bootstrapping_(statistics)&action=raw,
  "The bias-corrected and accelerated (BCa) bootstrap was developed by Efron in 1987", with a citation to this
  article. This is a secondary source. Efron and Tibshirani 1993 chapter 14 has the same title, "Better bootstrap
  confidence intervals", pp 178-201 (Crossref 10.1007/978-1-4899-4541-9_14).

### Efron and Tibshirani 1993, percentile interval

Bradley Efron and Robert J. Tibshirani, *An Introduction to the Bootstrap*, Chapman & Hall, 1993.

- Crossref https://api.crossref.org/works/10.1007/978-1-4899-4541-9: book, both authors, 1993, print ISBN
  9780412042317. Crossref names the publisher of this DOI as "Springer US".
- Chapter 13, "Confidence intervals based on bootstrap percentiles", pp 168-177:
  https://api.crossref.org/works/10.1007/978-1-4899-4541-9_13.
- Publisher name: https://api.crossref.org/works/10.1201/9780429246593 gives "Chapman and Hall/CRC". That record is
  dated 1994-05-15, so the bib keeps 1993 from the Springer record and gives no DOI, to avoid pairing one record's
  DOI with the other's publisher.
- OpenAlex https://api.openalex.org/works/W3106889297: title, both authors, 1993.

### Davison and Hinkley 1997, basic interval

A. C. Davison and D. V. Hinkley, *Bootstrap Methods and their Application*, Cambridge University Press, 1997,
DOI 10.1017/CBO9780511802843.

- Crossref https://api.crossref.org/works/10.1017/CBO9780511802843: monograph, both authors, Cambridge University
  Press, 1997-10-28.
- Chapter 5, "Confidence Intervals", pp 191-255: https://api.crossref.org/works/10.1017/cbo9780511802843.006.
- OpenAlex https://api.openalex.org/works/W4298872162: title, both authors, 1997.
- The name: the R `boot.ci` help, https://search.r-project.org/CRAN/refmans/boot/html/boot.ci.html, lists "the basic
  bootstrap interval ... the bootstrap percentile interval, and the adjusted bootstrap percentile (BCa) interval" and
  says "The formulae ... can be found in Chapter 5 of Davison and Hinkley (1997)". Wikipedia (above) gives the basic
  interval, "also known as the Reverse Percentile Interval", as Davison and Hinkley 1997 eq. 5.6, p. 194. The book
  itself was not read.

### Field and Welsh 2007, cluster bootstrap

C. A. Field and A. H. Welsh, "Bootstrapping Clustered Data", *Journal of the Royal Statistical Society: Series B
(Statistical Methodology)* 69(3):369-390, 2007, DOI 10.1111/j.1467-9868.2007.00593.x.

- Crossref https://api.crossref.org/works/10.1111/j.1467-9868.2007.00593.x: title, authors, journal, 69, 3, 369-390,
  2007.
- OpenAlex https://api.openalex.org/works/W2084007633: same fields.
- Fit: the abstract says "the cluster bootstrap gives consistent estimates under both the transformation and the
  random-effect model". The pair bootstrap is a cluster bootstrap with the Fail2Drive pair as the cluster. The paper's
  theory is for one-way arrays and functions of sums of squares. Our statistic (a rank-averaged best-match difference)
  is not covered by its theorems, so the citation names the method and does not claim its guarantee holds here.

### Verified, not added (no use in main.tex)

- Clopper and Pearson, "The Use of Confidence or Fiducial Limits Illustrated in the Case of the Binomial",
  *Biometrika* 26(4):404-413, 1934, DOI 10.1093/biomet/26.4.404. Crossref
  https://api.crossref.org/works/10.1093/biomet/26.4.404 and OpenAlex https://api.openalex.org/works/W2137591261
  agree on all fields.
- Politis and Romano, "Large Sample Confidence Regions Based on Subsamples under Minimal Assumptions", *The Annals of
  Statistics* 22(4):2031-2050, 1994, DOI 10.1214/aos/1176325770. Crossref
  https://api.crossref.org/works/10.1214/aos/1176325770 and OpenAlex https://api.openalex.org/works/W2122643824
  agree on all fields.

Ready bib entries for them:

```bibtex
@article{clopper1934use,
  title   = {The Use of Confidence or Fiducial Limits Illustrated in the Case of the Binomial},
  author  = {Clopper, C. J. and Pearson, E. S.},
  journal = {Biometrika},
  volume  = {26}, number = {4}, pages = {404--413}, year = {1934},
  doi     = {10.1093/biomet/26.4.404}
}
@article{politis1994large,
  title   = {Large Sample Confidence Regions Based on Subsamples under Minimal Assumptions},
  author  = {Politis, Dimitris N. and Romano, Joseph P.},
  journal = {The Annals of Statistics},
  volume  = {22}, number = {4}, pages = {2031--2050}, year = {1994},
  doi     = {10.1214/aos/1176325770}
}
```

## Ledger lines

Proposed lines for `upstream-99p/docs/CITATION_AUDIT.md`, which is read-only here and was not edited:

```
| `efron-1987-bca` | [confirmed] | Bradley Efron, "Better Bootstrap Confidence Intervals", JASA 82(397):171-185, 1987, DOI 10.1080/01621459.1987.10478410. Metadata agrees on Crossref and OpenAlex W2126728600. That it introduced BCa comes from Wikipedia only; the abstract does not name BCa. Used for the BCa interval. | [1](https://api.crossref.org/works/10.1080/01621459.1987.10478410) [2](https://openalex.org/W2126728600) |
| `efron-tibshirani-1993-introduction` | [confirmed] | Bradley Efron and Robert J. Tibshirani, An Introduction to the Bootstrap, Chapman & Hall, 1993. Crossref 10.1007/978-1-4899-4541-9 (1993, print ISBN 9780412042317); chapter 13 "Confidence intervals based on bootstrap percentiles", pp 168-177. Publisher name from Crossref 10.1201/9780429246593. Used for the percentile interval. | [1](https://api.crossref.org/works/10.1007/978-1-4899-4541-9) [2](https://api.crossref.org/works/10.1007/978-1-4899-4541-9_13) [3](https://openalex.org/W3106889297) |
| `davison-hinkley-1997-bootstrap` | [confirmed] | A. C. Davison and D. V. Hinkley, Bootstrap Methods and their Application, Cambridge University Press, 1997, DOI 10.1017/CBO9780511802843; chapter 5 "Confidence Intervals", pp 191-255. The basic interval's formula in chapter 5 per the R boot.ci help; the book was not read. Used for the basic interval. | [1](https://api.crossref.org/works/10.1017/CBO9780511802843) [2](https://api.crossref.org/works/10.1017/cbo9780511802843.006) [3](https://search.r-project.org/CRAN/refmans/boot/html/boot.ci.html) |
| `field-welsh-2007-clustered` | [confirmed] | C. A. Field and A. H. Welsh, "Bootstrapping Clustered Data", JRSS B 69(3):369-390, 2007, DOI 10.1111/j.1467-9868.2007.00593.x. Metadata agrees on Crossref and OpenAlex W2084007633; the abstract states the cluster bootstrap's consistency under two models. Used for resampling pairs as clusters; its theorems do not cover our statistic. | [1](https://api.crossref.org/works/10.1111/j.1467-9868.2007.00593.x) [2](https://openalex.org/W2084007633) |
```

## Open items

1. **Clopper-Pearson and the sub-pool coverage test are not in the paper.** If review round 11 or a later round
   reports `interval-calibration` in main.tex, add the two entries above and cite them at first use.
2. **The 67-pair draws (L587-595) were not cited.** They are draws without replacement from a finite pool, which is
   subsampling in form. Politis and Romano's result needs the subsample to be a vanishing share of the sample
   (b/n → 0), and here b/n = 67/100. The paper corrects for that with a finite-population factor, which is a survey
   sampling idea (no source was looked up). Citing Politis and Romano there would suggest a guarantee that does not
   hold. This is the orchestrator's call; I left it uncited.
3. **Jaccard (L361-363) is defined in the text and not cited.** A reviewer is unlikely to require a source. Jaccard
   1912 (*New Phytologist*) was not looked up.
4. The BCa attribution to Efron 1987 rests on Wikipedia plus the chapter title in Efron and Tibshirani. The JASA text
   itself was not read.

## Edits

- `docs/mock-paper/neurips/refs.bib`: four entries (`efron1987better`, `efron1993introduction`,
  `davison1997bootstrap`, `field2007bootstrapping`), each with a source comment.
- `docs/mock-paper/neurips/main.tex`: four citation-only changes at L371 (one key added to the existing `\citep`),
  L619, L624 and L625. No word changed. The L624-625 citations sit inside the existing parentheses and render as
  "(BCa [Efron, 1987])" and "(basic bootstrap [Davison and Hinkley, 1997])".
- `docs/mock-paper/neurips/mock-paper-neurips.pdf`: rebuilt.

## Build check (measured)

Tectonic exit 0, 19 pages, 0 overfull boxes, 0 "undefined" lines in `main.log`, no warnings in `main.blg`, no `[?]`
in `pdftotext` output. All four new works appear in the reference list.

## Commands

```bash
grep -n 'bootstrap\|BCa\|percentile\|Clopper\|Spearman\|Ward\|Jaccard\|cluster\|Holm\|...' docs/mock-paper/neurips/main.tex
grep -n -i 'clopper\|calibrat\|subsampl\|without replacement\|finite' main.tex results/h21/interval-calibration/*.md results/h21/floor-ratio-ci/*.md
curl -s https://api.crossref.org/works/{10.1080/01621459.1987.10478410,10.1007/978-1-4899-4541-9,10.1017/CBO9780511802843,10.1111/j.1467-9868.2007.00593.x,10.1093/biomet/26.4.404,10.1214/aos/1176325770}
curl -s https://api.crossref.org/works/10.1007/978-1-4899-4541-9_{13,14,22}
curl -s https://api.crossref.org/works/10.1017/CBO9780511802843.00{3,4,5,6,7}
curl -s https://api.crossref.org/works/10.1201/9780429246593
curl -s https://api.openalex.org/works/doi:<each DOI above>
curl -sL https://search.r-project.org/CRAN/refmans/boot/html/boot.ci.html
curl -sL "https://en.wikipedia.org/w/index.php?title=Bootstrapping_(statistics)&action=raw"
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np --keep-logs
grep -c -i overfull $TMPDIR/np/main.log; grep -c -i undefined $TMPDIR/np/main.log; grep -i warn $TMPDIR/np/main.blg
pdftotext $TMPDIR/np/main.pdf - | grep -c '\[?\]'
cp $TMPDIR/np/main.pdf mock-paper-neurips.pdf
python3 -I -   # cite keys vs bib keys: 42 uses, 37 keys, 37 entries, 0 missing, 0 uncited
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
