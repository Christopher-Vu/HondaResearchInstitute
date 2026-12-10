# Citation audit round 8: NeurIPS mock paper, review-11 text and round-7 open items, 2026-12-09

Scope: every change to `docs/mock-paper/neurips/main.tex` since round 7's commit 829db04, up to 639ab6d. That covers
review round 11 (c02de17, 822348c, e84db2a, c1ce0d5, 6027047). Rounds 1-7 settled entries were not re-read. Line
numbers are after this round's edit (b6d45eb).

## Summary

- Review round 11 moved the H27 interval detail to Appendix E and wrote a short summary into the main text (L614-627).
  That summary is now the **first** place the paper names the percentile, BCa and basic intervals, but the citations
  stayed in the appendix (L1231, L1238-1239). I **added the three existing keys at L618 and L620**. No word changed,
  and the appendix citations stay as they are.
- **BCa attribution (round 7 item 4): now rests on two fetched peer-reviewed abstracts, not only Wikipedia.** The
  JASA text itself was still not read. See Task 2b.
- **L745 replay routes (round 7 item 1): still open.** The route list is not in this clone. Every source in the clone
  calls the routes "Town12 garage routes". No source here says "Bench2Drive". I did not edit the sentence.
- Review round 11 added no `\cite` command, and no new sentence about another work needs a new source.
- Measured after the fix (comment lines excluded): 46 key uses, 38 distinct keys, 38 bib entries, 0 missing, 0
  uncited. Build: tectonic exit 0, 20 pages (the same as the committed PDF before this round), 0 overfull boxes,
  0 "undefined" lines in `main.log`, no warnings in `main.blg`, 0 `[?]` in `pdftotext` output.

## Task 1: changes since round 7, and every citation and outside-work claim in them

`git log --oneline 829db04..HEAD -- docs/mock-paper/neurips/main.tex`: c02de17 (try count), 822348c (interval
calibration, H27 to appendix), e84db2a (Lane T table, H2 sign, H4 drop reason, power check, checklist), c1ce0d5
(BCa defined in main text), 6027047 (Lane T targets overlap), 639ab6d (merge). None of them adds or removes a
`\cite` command. The appendix text at L1201-1271 was moved from the main text. Its citations were settled in round 6.

| Line | Text | Outside work | Citation | Verdict |
|---|---|---|---|---|
| 304 | try count 268 | none | — | internal |
| 614-627 | "puts the fresh 1.27 inside m23's percentile interval ... the bias-corrected and accelerated (BCa) and the basic interval ... a coverage test on 300 real sub-pools" | percentile, BCa and basic bootstrap intervals | **none before this round**; the citations were only at L1231, L1238-1239 | **Fixed by adding citations only**: `efron1993introduction` at L618, `efron1987better` and `davison1997bootstrap` at L620. All three keys were verified in round 6. The coverage test is our own simulation and is described in full at L1243-1256. It needs no source. |
| 745-748 | "Its replay is expert driving on Bench2Drive training routes. A dry run before training ..." | Bench2Drive | none here; `jia2024bench2drive` at L821 | **Still unverified; not edited** (open item 1). The dry-run counts come from `docs/prereg-closed-loop.md:49-52`. |
| 754, 785, 1342, 1352 | Holm | Holm | `holm1979simple` at L754 (first body use) | supported (R5) |
| 786-796 | A3 − A2 sign; targets "overlap in kind" (braking lead vehicle, obstacles, crossing pedestrian, construction zone) | none | — | internal (from the lane's target lists) |
| 821-830 | "PlanT's scenario tree lacked five Bench2Drive scenario files and the harness counted the empty drive as lost; the thirteenth fails setup in both lanes" | PlanT 2.0 code, Bench2Drive scenario files | PlanT 2.0 at L708, Bench2Drive at L821 | Supported by our own record: `docs/WHAT_BROKE.md` 2026-12-09 entry says that PlanT's tree "lacks five Bench2Drive scenario files that SimLingo's `Bench2Drive/scenario_runner` has". This describes our harness, not a claim about the published work. |
| 914-920 | "percentile pair-bootstrap interval ... (BCa), but a coverage test" | percentile, BCa | first use cited at L618-620 now | supported |
| 945-951 | power checks on a stand-in | none | — | internal |
| 954-962 | H4 drops, Lane T audit passed | Bench2Drive | cited at L821 | supported |
| 1201-1271 (Appendix E) | moved text | percentile, BCa, basic intervals; finite-population factor | L1231, L1238-1239 (R6); L1220 uncited (R7 item 3) | unchanged |
| 1318-1344 (Table, Lane T) | "The level for H1 is Holm's over the two lanes" | Holm | cited at L754 | supported |
| 1410-1513 (checklist) | file paths, Lane T train wall time on A40 | none | — | internal |

One wording point checked and left alone. L619 calls the basic interval "bias-corrected". The basic interval
reflects the bootstrap quantiles around the point estimate. So a bootstrap distribution that sits below the point
moves the interval up, which is a bias correction in the loose sense the paper uses. The paper does not attribute
that word to Davison and Hinkley, so it is not a citation matter.

## Task 2a: round 7 item 1, the Lane T replay routes (L745)

**Not settled by this clone; sentence left unchanged.**

What the clone holds:

- `docs/research/experiments/closed-loop-s4/assemble.py:10-14, :73-80`: the generic data and the Lane T replay both
  come from `collected(lane, "garage", LISTS / "garage-town12.txt")`, that is,
  `results/closed-loop/lists/garage-town12.txt`. The Lane T replay is "the garage routes after A1's".
- `docs/research/experiments/closed-loop-s4/audit.py:84` reads the same list file, and `results/closed-loop/audit/T.json`
  records only the counts (604 route files, 1,552 routes, passed). It does not record the route paths.
- `results/closed-loop/lists/` **does not exist in this clone**, and neither do `.runtime/` and
  `results/savio/closed-loop-data/`. `git log --all -S garage-town12` finds only the commits that name the file
  (960b68f, 6e9a9b1, 9b9bb92, 7d33d08). No commit adds the file.
- Every description in the clone says "garage": "80% generic Town12 garage data" (`docs/JOURNAL.md:546`), "drove 3
  Town12 garage routes" on "SimLingo's garage-derived autopilot trees" (`docs/STATUS.md:195-196`). Only the plan says
  "ordinary Bench2Drive training routes outside Town13" (`docs/prereg-closed-loop.md:53`).

Why it stays open: CARLA's Leaderboard 2.0 training routes are in Town12, and Bench2Drive's repo ships the same
`routes_training.xml` (round 7). So a Town12 list could be cut from either `carla_garage/data/50x38_Town12` or that
XML. Only the paths in the list show which one.

**The file that settles it:** `results/closed-loop/lists/garage-town12.txt` in Chris's Savio checkout (or the route
paths in `cl-arms/T/manifest.json`). If its lines point into `carla_garage/data/50x38_Town12/`, change "Bench2Drive
training routes" to "Town12 training routes" at L745, with no new citation. If they point to Bench2Drive's
`routes_training.xml`, the words stand, and `\citep{jia2024bench2drive}` moves from L821 to L745.

## Task 2b: round 7 item 4, the BCa attribution

**Primary record fetched; the attribution is now supported by two peer-reviewed abstracts. The JASA text was not
read.** The paper still names bias-corrected intervals, so the key is now cited at their first main-text use (L620).

- Crossref, https://api.crossref.org/works/10.1080/01621459.1987.10478410: "Better Bootstrap Confidence
  Intervals", Bradley Efron, *Journal of the American Statistical Association* 82(397):171-185, published 1987-03,
  publisher Informa UK Limited. Crossref has no abstract for it.
- OpenAlex, https://api.openalex.org/works/doi:10.1080/01621459.1987.10478410 (W2126728600): the same title, author,
  year, volume, issue and pages. Abstract (rebuilt from the inverted index): "In practice, tricks based on
  transformations, bias corrections, and so forth, are often used to improve their accuracy. The bootstrap confidence
  intervals discussed in this article automatically incorporate such tricks ... The new intervals incorporate an
  improvement over previously suggested methods, which results in second-order correctness in a wide variety of
  problems." The abstract does not say "BCa" or "acceleration".
- The link to BCa comes from a peer-reviewed source: Peter Hall, "Theoretical Comparison of Bootstrap Confidence
  Intervals", *Annals of Statistics* 16:927-953, 1988, https://api.crossref.org/works/10.1214/aos/1176350933. Its
  abstract says: "Percentile-t and accelerated bias-correction emerge as the most promising ... we confirm Efron's
  conjecture that accelerated bias-correction is second-order correct ... and give a simple interpretation of the
  acceleration constant." So the method that Efron 1987 says gives "second-order correctness" is the "accelerated
  bias-correction", and Hall names it as Efron's.
- Supporting, by the same author: DiCiccio and Efron, "Bootstrap confidence intervals", *Statistical Science*
  11(3):189-228, 1996, https://api.crossref.org/works/10.1214/ss/1032280214. Its abstract lists "$BC_a$" among
  "four bootstrap confidence interval procedures". It does not give a year of origin in the abstract.
- Not read: the JASA PDF (OpenAlex marks it closed). The Project Euclid PDF of DiCiccio and Efron returned a bot
  check. A university mirror of it was blocked by this session's permission rules, and I did not try to get around
  that. JSTOR 2289144 was not tried.
- `refs.bib`: the `efron1987better` source comment now records the OpenAlex abstract and Hall 1988. No field changed.

Reading of "first named": the main text at L619-620 now names "the bias-corrected and accelerated (BCa)" interval,
added by c1ce0d5 and 822348c. That is earlier than the appendix use at L1238. So the citation goes at L620.

## Task 3: named statistical methods

| Method | First use in main.tex | Citation | Decision |
|---|---|---|---|
| Bootstrap (pair bootstrap) | L70 abstract, L136 contributions; method at L378 | `efron1979bootstrap`, `field2007bootstrapping` at L378 | Cited at the method's definition (settled R4, R6). The abstract and contribution list cite nothing anywhere, as in earlier rounds. |
| Route-cluster bootstrap | L753 | covered by `field2007bootstrapping` (L378, cluster bootstrap) | Enough. It is the same resampling of clusters, with routes as the clusters (R7). |
| Percentile interval | **L618** (was uncited there) | `efron1993introduction` **added at L618** | Fixed. |
| BCa interval | **L620** (was uncited there) | `efron1987better` **added at L620** | Fixed; attribution is now from peer-reviewed abstracts (Task 2b). |
| Basic interval | **L620** (was uncited there) | `davison1997bootstrap` **added at L620** | Fixed (verified R6 from Crossref and the R `boot.ci` help; the book was not read). |
| Holm's step-down correction | L754 | `holm1979simple` | Supported (R5). |
| Spearman rank correlation | **not in main.tex** (grep "Spearman", "rank correl", "correlat": no body hit) | — | Needs no citation. "Rank-averaged best match" (L367) is our own score, defined in place, and not a rank correlation. |
| Clopper-Pearson interval | **not in main.tex** (grep "Clopper", "binomial", "exact interval": no hit) | — | Needs no citation. The coverage test reports the miss rates 12.3% and 10.3% without an interval. If a later round adds an interval for them, add `clopper1934use` (verified in R6) at that place. |
| Coverage test on sub-pools | L621, method at L1243-1256 | none | Needs none. It is our own simulation, and the paper describes it in full. |
| Finite-population factor | L1220 (appendix) | none | Still open (R7 item 3: Cochran 1977 not read). |
| Ward clustering, Jaccard | L292, L369 | `ward1963hierarchical`, `jaccard1912distribution` | Settled (R4, R7). |
| Non-inferiority margin, one-sided paired test | L752, L821-823 | none | Needs none. These are standard test designs, and the paper gives the margin (−2) and the rule (one-sided lower bound at or above it) in place. |

## Task 4: ledger lines for entries added in rounds 4-8

Proposed for `upstream-99p/docs/CITATION_AUDIT.md`, which is read-only here and was not edited. Rounds 4-7 lines are
copied from their reports. Round 8 added no new entry. It updates the `efron-1987-bca` line with this round's
evidence.

```
| `plant2-object-planner` | [confirmed] | Title: "PlanT 2.0: Exposing Biases and Structural Flaws in Closed-Loop Driving". arXiv:2511.07292 [cs.RO], v1 submitted 10 Nov 2025, no later version, no journal reference or DOI (checked 2026-12-09). Authors: Simon Gerstenecker, Andreas Geiger, Katrin Renz (same authors as Fail2Drive, a different paper). Abstract: "a lightweight, object-centric planning transformer designed for autonomous driving research in CARLA"; its object-level input "can be easily perturbed". Code and model released at github.com/autonomousvision/plant2; the README's BibTeX is an arXiv @misc. No venue found on arXiv, OpenAlex or the README. The abstract's state-of-the-art claim (Longest6 v2, Bench2Drive, CARLA validation) was not checked. | [1](https://arxiv.org/abs/2511.07292) [2](https://github.com/autonomousvision/plant2) |
| `holm-1979-sequential` | [confirmed] | Sture Holm, "A Simple Sequentially Rejective Multiple Test Procedure", Scandinavian Journal of Statistics 6(2):65-70, 1979. No DOI. Title, author, volume and pages agree on OpenAlex W2121044470 and zbMATH Zbl 0402.62058; issue 2 and JSTOR 4615733 come from Wikipedia's citation only. Used for the Holm correction over the two lanes' H1 tests. | [1](https://openalex.org/W2121044470) [2](https://zbmath.org/?q=ti%3Asequentially+rejective+au%3AHolm+py%3A1979) [3](https://www.jstor.org/stable/4615733) |
| `efron-1987-bca` | [confirmed] | Bradley Efron, "Better Bootstrap Confidence Intervals", JASA 82(397):171-185, 1987, DOI 10.1080/01621459.1987.10478410. Metadata agrees on Crossref and OpenAlex W2126728600. The OpenAlex abstract says the new intervals give "second-order correctness"; Hall (Ann. Statist. 16:927-953, 1988, DOI 10.1214/aos/1176350933) says in its abstract that it confirms "Efron's conjecture that accelerated bias-correction is second-order correct". DiCiccio and Efron (Stat. Sci. 11(3):189-228, 1996) list BCa among bootstrap interval procedures. The JASA text was not read. Used for the BCa interval. | [1](https://api.crossref.org/works/10.1080/01621459.1987.10478410) [2](https://openalex.org/W2126728600) [3](https://api.crossref.org/works/10.1214/aos/1176350933) [4](https://api.crossref.org/works/10.1214/ss/1032280214) |
| `efron-tibshirani-1993-introduction` | [confirmed] | Bradley Efron and Robert J. Tibshirani, An Introduction to the Bootstrap, Chapman & Hall, 1993. Crossref 10.1007/978-1-4899-4541-9 (1993, print ISBN 9780412042317); chapter 13 "Confidence intervals based on bootstrap percentiles", pp 168-177. Publisher name from Crossref 10.1201/9780429246593. Used for the percentile interval. | [1](https://api.crossref.org/works/10.1007/978-1-4899-4541-9) [2](https://api.crossref.org/works/10.1007/978-1-4899-4541-9_13) [3](https://openalex.org/W3106889297) |
| `davison-hinkley-1997-bootstrap` | [confirmed] | A. C. Davison and D. V. Hinkley, Bootstrap Methods and their Application, Cambridge University Press, 1997, DOI 10.1017/CBO9780511802843; chapter 5 "Confidence Intervals", pp 191-255. The basic interval's formula in chapter 5 per the R boot.ci help; the book was not read. Used for the basic interval. | [1](https://api.crossref.org/works/10.1017/CBO9780511802843) [2](https://api.crossref.org/works/10.1017/cbo9780511802843.006) [3](https://search.r-project.org/CRAN/refmans/boot/html/boot.ci.html) |
| `field-welsh-2007-clustered` | [confirmed] | C. A. Field and A. H. Welsh, "Bootstrapping Clustered Data", JRSS B 69(3):369-390, 2007, DOI 10.1111/j.1467-9868.2007.00593.x. Metadata agrees on Crossref and OpenAlex W2084007633; the abstract states the cluster bootstrap's consistency under two models. Used for resampling pairs as clusters; its theorems do not cover our statistic. | [1](https://api.crossref.org/works/10.1111/j.1467-9868.2007.00593.x) [2](https://openalex.org/W2084007633) |
| `jaccard-1912-community` | [confirmed] | Paul Jaccard, "The Distribution of the Flora in the Alpine Zone", New Phytologist 11(2):37-50, 1912, DOI 10.1111/j.1469-8137.1912.tb05611.x. Metadata agrees on Crossref and OpenAlex W2123402141. Full text read in the archive.org scan of vol. 11: p. 39 defines the "coefficient of community" as species common to two districts over the total species in both (x 100), i.e. intersection over union. A translation of a 1907 French article; the 1901 Bulletin SVSN 37:547-579 paper (DataCite 10.5169/seals-266450) was not read. Used for the Jaccard overlap's definition. | [1](https://api.crossref.org/works/10.1111/j.1469-8137.1912.tb05611.x) [2](https://openalex.org/W2123402141) [3](https://archive.org/details/in.ernet.dli.2015.271400) |
```

Round 6 also verified `clopper1934use` but did not add it to `refs.bib`, because the paper does not use it. Its line
belongs in the ledger only if a later round cites it.

## Open items

1. **L745 replay routes.** The file that settles it is `results/closed-loop/lists/garage-town12.txt` on Savio, or
   the route paths in `cl-arms/T/manifest.json`. Chris can run `head garage-town12.txt`. The two possible fixes are
   in Task 2a.
2. **Efron 1987 full text** was not read. The attribution now rests on Hall 1988's abstract and Efron's own 1987
   abstract, both fetched. Reading JASA p. 171-172 (JSTOR 2289144) would close it.
3. Round 7 items 2 and 3 stand: Jaccard 1901 and Cochran 1977 were not read.
4. **Merge note.** Review round 12 is cutting main.tex to nine pages at the same time. My edit touches only L618 and
   L620, inside the H27 summary paragraph. If round 12 rewrites or drops that paragraph, keep the three citations at
   whichever sentence first names the percentile, BCa and basic intervals.

## Edits

- `docs/mock-paper/neurips/main.tex` L618: `~\citep{efron1993introduction}` after "percentile interval". L620:
  `~\citep{efron1987better}` after "(BCa)" and `~\citep{davison1997bootstrap}` after "the basic interval". No word
  changed. It renders as "percentile interval [Efron and Tibshirani, 1993]", "(BCa) [Efron, 1987]" and "basic
  interval [Davison and Hinkley, 1997]".
- `docs/mock-paper/neurips/refs.bib`: the `efron1987better` source comment now has the round-8 evidence. No entry
  added, and no field changed.
- `docs/mock-paper/neurips/mock-paper-neurips.pdf`: rebuilt.

## Commands

```bash
git log --oneline -- docs/mock-paper/neurips/main.tex
git diff -U0 829db04 HEAD -- docs/mock-paper/neurips/main.tex | grep -v '^[-+]%'
grep -n -i 'cite[pt]\|bca\|bias-corrected\|basic\|percentile\|holm\|spearman\|clopper\|bootstrap\|coverage' main.tex
grep -n -i 'rank\|correlat\|kendall\|permutation\|wilson\|bonferroni\|non-inferior\|finite-pop\|binomial\|one-sided' main.tex
cat docs/research/experiments/closed-loop-s4/assemble.py; sed -n 1,60p docs/research/experiments/closed-loop-s4/collect.sbatch
sed -n 70,110p docs/research/experiments/closed-loop-s4/audit.py; cat results/closed-loop/audit/T.json results/closed-loop/freeze-T.md
find . results/savio -maxdepth 6 -iname '*garage*'; ls results/closed-loop/lists .runtime results/savio/closed-loop-data   # none exist
grep -rn -i 'garage-town12\|50x38\|routes_training' . ; git log --all --oneline -S garage-town12
grep -n -i garage docs/STATUS.md docs/JOURNAL.md docs/WHAT_BROKE.md CONFLICTS.md; sed -n 40,60p docs/prereg-closed-loop.md
curl -s https://api.crossref.org/works/10.1080/01621459.1987.10478410
curl -s "https://api.openalex.org/works/doi:10.1080/01621459.1987.10478410"   # abstract from abstract_inverted_index
curl -s https://api.crossref.org/works/10.1214/ss/1032280214; curl -s "https://api.openalex.org/works/doi:10.1214/ss/1032280214"
curl -sL https://projecteuclid.org/.../10.1214/ss/1032280214.pdf   # bot check (Incapsula)
curl -s https://api.crossref.org/works/10.1214/aos/1176350933; curl -s https://api.crossref.org/works/10.1007/978-1-4899-4541-9_14
cd docs/mock-paper/neurips && mkdir -p $TMPDIR/np && tectonic -X compile main.tex --outdir $TMPDIR/np --keep-logs
grep -c -i overfull $TMPDIR/np/main.log; grep -c -i undefined $TMPDIR/np/main.log; grep -i warn $TMPDIR/np/main.blg
pdfinfo $TMPDIR/np/main.pdf; pdftotext $TMPDIR/np/main.pdf - | grep -c '\[?\]'
/opt/miniconda3/bin/python -I -   # cite keys vs bib keys: 46 uses, 38 keys, 38 entries, 0 missing, 0 uncited
cp $TMPDIR/np/main.pdf mock-paper-neurips.pdf
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
