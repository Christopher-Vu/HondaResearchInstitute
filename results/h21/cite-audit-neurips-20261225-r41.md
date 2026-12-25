# Citation audit round 41: text changed since r40, and the four uses no round since r30 re-read, 2026-12-25

Scope: every `\citep`/`\citet`/`\cite` in `docs/mock-paper/neurips/` whose sentence changed since cite audit r40's base
19351e90 (`git diff 19351e90..origin/main -- docs/mock-paper/neurips`; the changes are r40's own `refs.bib` edit, review
r54's commits fd026661 to 966a6d17 and review r55's 34c4b2cc), every bib entry those uses name, and the four oldest uses
that no audit since r30 has re-read. Base is origin/main at dacf1307, which did not move during this round (fetched
again before the final build). Line numbers are at dacf1307. Branch `lw/20261225-113545-10610`. This is a restart: the
first attempt (lworker 20261225-062540-13200) left no output, so everything below was fetched today. `gaps/sealed/` and
UniAD files were not opened.

Status: done.

## Counts

- **No `\cite` command is in a printed line added since r40.** A script over the diff's hunks lists 23 added printed
  lines: r54's D46-D49 definitions and its D47 and D49 paragraphs in Appendix E, r54's post hoc counts (Sections 4.2
  and 6, Appendix G, the Timeline and checklist item 7), and r55's D48 clause. None has a citation command.
- **5 citation uses are in scope.** One is `efron1987better` at `main.tex:1791`: r55's changed sentence at
  `main.tex:1798` says "BCa" again, and that name rests on the cite at 1791. The other four are the oldest uses (see
  "How the four oldest were found"). They give 5 claim rows: **5 supported, 0 unsupported, 0 wrong.** One of them
  (Jaccard, row 5) could not be read again today. It is supported only by round 7's direct read, so it is also on the
  unverified list.
- **6 bib entries were checked**: the five keys above plus `liu2023reflect`, whose fields r40 changed. All 6 match
  Crossref, OpenAlex, arXiv or PMLR. `attaoui2024clustering` and `fahmy2021hudd` were fetched again too, next to the
  scope, and they also match.
- **No file under `docs/mock-paper/` was edited.** Nothing was wrong, so there was nothing to fix.
- Build: 29 pages, 0 undefined references, 0 overfull boxes, and the body ends on page 9 (measured). It is the same as
  r40's and r55's final build. The committed PDF's text is the same as a fresh build of dacf1307.

## Findings to read first

1. **Both Swann et al. uses hold against the paper's own words, read today.** arXiv HTML v2, Sec. 3.2: "we define a set
   of per-feature activation statistics". Appendix C.1 has Eqs. 7-12, and B7's docstring
   (`src/baselines/activation_stats.py:1-40`) follows them term by term. These are the hysteresis with τ_on = 0.1 and
   off at exactly 0, E⁺ as the episodes where a feature is ever > 0, onsets as 0→1 transitions, peak magnitude over E⁺,
   and relative run length r/T over E⁺. The paper uses the four statistics in a generality classifier (Eq. 13, a
   logistic regression). It never uses them as a failure signal: "failur" occurs twice, and both are in other senses.
   So "using them as a signal for failure groups is our construction" holds. This is the first direct read of these
   sections since r13 (2026-12-11).
2. **SliceLine now has its published abstract behind it, not only its title.** OpenAlex W3173326111 (ACM's abstract)
   says "we present an elegant linear-algebra-based enumeration algorithm" and that "efficient sparse linear algebra
   renders exact enumeration feasible". Rounds 34-36 judged the sentence by the title alone.
3. **Jaccard 1912 could not be read again under this round's method.** OpenAlex W2123402141 lists one full text, Wiley's
   `pdfdirect` (bronze). It answered 403 with a Cloudflare "Just a moment..." page, and I did not retry it. Crossref and
   OpenAlex have no abstract. The use still rests on round 7's read of p. 39 (an archive.org scan, 2026-12-09). That
   scan is outside this round's sources, so I did not fetch it.
4. **Swann et al. still has no CoRL 2026 pages.** Today's PMLR index lists CoRL volumes up to "CoRL 2025".
   OpenAlex W7139930553 has only the arXiv location, and arXiv v2 has no journal_ref. So "To appear" with no pages is
   still right.
5. **Item 359 (Attaoui et al., published text) is still open.** ORBilu's accepted version failed TLS verification
   again, under both curl's CA bundle and Python's `certifi` bundle. I did not retry it without verification. Crossref's
   abstract is unchanged and still lacks "nine", "injected" and "automotive". The row is as r40 left it: supported by
   the arXiv v3 text after acceptance, unverified in the published text.

## How the four oldest were found

Rounds 34 (2026-12-20) and 36 (2026-12-20) judged every use in the paper. Round 36 says that 4 of its 47 verdicts "rest
on the project's earlier direct reads of the source: Swann et al. §3.2 twice ..., Jaccard p. 39 (round 7) and
SliceLine's title (ledger and round 35's Crossref record)". Its "Unverified" item 5 calls these "re-used direct reads,
not repeated today". Round 34 used the same earlier reads for them (r13 for Swann, r24 for Jaccard, the title for
SliceLine). Rounds 37 to 40 do not have them in scope. A grep of those reports finds Swann, Dr. VLA and SliceLine in no
use table. Jaccard appears only in r37 row 30, "As r36; the code matches the text". Every other use was read in its
source by r36 or a later round. The four, oldest last read first:

| # | use | last direct read of the source before today |
|---|---|---|
| 5 | `jaccard1912distribution`, `main.tex:520-521` | round 7, 2026-12-09 (archive.org scan, p. 39); 1901 originals in round 9 |
| 3 | `swann2026sparse`, `main.tex:258-259` | `docs/step0-trackA-findings.md` (PDF, 2026-10-01); round 13 (arXiv HTML v2, 2026-12-11) |
| 4 | `swann2026sparse`, `main.tex:507-508` | as row 3 |
| 2 | `sagadeeva2021sliceline`, `main.tex:229-230` | title only: the ledger (`CITATION_AUDIT.md:307`) and r35's Crossref record. r35 fetched the title after r30, but no round read beyond it |

## Citation uses in scope

| # | file:line | key | claim | evidence (fetched 2026-12-25) | verdict |
|---|---|---|---|---|---|
| 1 | `main.tex:1791`, `:1798` | `efron1987better` | D48's lead "includes 0 under BCa"; r55's changed clause, "on the locked score with reversed ties it includes 0 under BCa and the two-stage bootstrap", uses the same name | OpenAlex W2126728600 abstract (still `oa_status` closed): "The new intervals incorporate an improvement over previously suggested methods, which results in second-order correctness"; it does not use the name BCa. The name rests on a secondary source recorded at `refs.bib:590-631` (r17): Efron and Narasimhan 2020, "The bca level-alpha endpoints (Efron, 1987), (2.2)". D48's protocol (`results/h21/d48-h28-metric-interval/protocol.md:4`) says "BCa is bca-floor's". `results/h21/bca-floor/run.py:147-163` computes (2.2), with z0 from the mid-rank share and a jackknife acceleration (read today). The numbers in r55's clause are facts, not a citation claim, and were not rechecked here | supported (secondary for the name, as since r8) |
| 2 | `main.tex:229-230` | `sagadeeva2021sliceline` | "SliceLine finds slices with linear algebra" | Published abstract (OpenAlex W3173326111; ACM's record): "we present an elegant linear-algebra-based enumeration algorithm, which allows for fast enumeration and automatic parallelization on top of existing ML systems"; "effective pruning and efficient sparse linear algebra renders exact enumeration feasible". The title (Crossref 10.1145/3448016.3457323) is "SliceLine: Fast, Linear-Algebra-based Slice Finding for ML Model Debugging". The abstract also supports the paragraph's opening sentence: it finds slices "where a trained model performs significantly worse than on the entire training/test data". Ledger `CITATION_AUDIT.md:307` [corrected] (the entry has the corrected pages and DOI) | supported |
| 3 | `main.tex:258-259` | `swann2026sparse` | "The per-feature statistics of Dr. VLA are the basis of our B7 rival; using them as a signal for failure groups is our construction" | arXiv HTML v2 (`arxiv.org/html/2603.19183v2`, read today). Sec. 1: "We offer Dr. VLA, an open-source and user-friendly software package for SAE training, feature evaluation, and policy steering in VLAs". Sec. 3.2: "we define a set of per-feature activation statistics that summarize how each feature behaves within episodes and across the dataset"; "Each feature j is summarized by four activation statistics: Episode coverage ..., Mean onset count ..., Mean activation magnitude ..., Relative run length". B7's κ combines the same four (`src/baselines/activation_stats.py:28`). The paper uses them only for a generality classifier, "P(general \| m) = σ(β0 + β1 ō + β2 c + β3 ā + β4 ℓ̄r)" (Eq. 13). "failur" occurs twice: "despite being able to observe failures" (Sec. 1) and the classifier's "common failure modes" (Sec. 4.3). Neither is a failure signal. Ledger `CITATION_AUDIT.md:104` and `:339` [confirmed] (record and venue) | supported |
| 4 | `main.tex:507-508` | `swann2026sparse` | B7-pool is "Statistics of a sparse dictionary's latents on the queries, after Dr.~VLA" | App. C.1 (HTML v2): Eq. 7, s_t = 1 "if f_j(x_t) > τ_on", 0 "if f_j(x_t) = 0", s_{t-1} "otherwise", "with activation threshold τ_on = 0.1"; Eq. 8, an onset "at each 0→1 transition"; E⁺_j, the episodes where "f_j(x_t) > 0" at some t; peak "averaged across all episodes in which it is active"; Eqs. 11-12, run length r_j = (1/o_j) Σ s_t, averaged over E⁺ as r/T. B7's docstring points 1-3 (`activation_stats.py:12-25`) state the same rules (CONFLICTS.md C18) | supported |
| 5 | `main.tex:520-521` | `jaccard1912distribution` | "The Jaccard overlap of two sets is the size of their intersection over the size of their union" | **Not read again today.** Crossref and OpenAlex (W2123402141) give the record but no abstract. OpenAlex's only full-text location, `onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1469-8137.1912.tb05611.x`, answered 403 with a Cloudflare page, and I did not retry it. Prior evidence (`refs.bib:719-731`): round 7 read p. 39 in the archive.org scan of *New Phytologist* vol. 11, the "coefficient of community", species common to two districts over all species of both, × 100. Round 9 read the same definition in the 1901 originals (e-periodica OCR). Not in the ledger | supported on round 7's read; unverified today |

**Next to the scope, not counted.**

- `attaoui2024clustering` and `fahmy2021hudd` (`main.tex:240-243`). The printed sentence is unchanged since r40, and
  r55 added only a tag (concern 359, a judgment call for Jerry). Today's Crossref and OpenAlex abstracts are the same
  as r40's, so r40's rows 1a-1d and 2 stand. The ORBilu accepted versions were tried again: curl gave error 60, and
  Python with `certifi` gave `CERTIFICATE_VERIFY_FAILED`. ACM was not retried, because r40 and r55 both got a
  Cloudflare 403.
- `liu2023reflect` (`main.tex:282-283`). The sentence is unchanged, and r40 read it in the published PDF. Only its bib
  entry is in scope (below).
- D47's new text (`main.tex:1756`) prints "Jaccard 0.30 to 0.48". That uses the measure defined and cited at
  `main.tex:520-521`, so no new citation is needed.

## Bib entries (all keys in scope)

| key | refs.bib | primary record (fetched 2026-12-25) | match |
|---|---|---|---|
| `efron1987better` | `refs.bib:632-641`. Efron. JASA 82(397):171--185, 1987, doi 10.1080/01621459.1987.10478410 | Crossref: "Better Bootstrap Confidence Intervals", Efron, Bradley; *Journal of the American Statistical Association* 82(397) 171-185, issued 1987-03. OpenAlex W2126728600: same volume, issue and pages | yes |
| `liu2023reflect` | `refs.bib:291-302` (r40's fix). Liu, Bahety, Song. "Proceedings of The 7th Conference on Robot Learning (CoRL)", PMLR vol. 229, 3468--3484, 2023, arXiv 2306.15724 | PMLR `v229/liu23g.html`: `citation_title` the same, three `citation_author` in the same order, `citation_firstpage` 3468, `citation_lastpage` 3484, publisher PMLR. Its BibTeX gives booktitle "Proceedings of The 7th Conference on Robot Learning", volume 229, series "Proceedings of Machine Learning Research", year 2023. OpenAlex W4382603221 gives pages 3468-3484, with the PMLR page as `publishedVersion`. The arXiv API (v4) gives the same title and authors, comment "Conference on Robot Learning (CoRL) 2023". "(CoRL)" was added to the booktitle by r40, as in `zhang2023cat` | yes |
| `swann2026sparse` | `refs.bib:316-324`. Swann, McGranahan, Buurmeijer, Kennedy III, Schwager. CoRL 2026, "To appear", arXiv 2603.19183 | arXiv API 2603.19183v2: same title, five authors in the same order (the API has "Monroe Kennedy"; the paper's own author line in HTML v2, read today, has "Monroe Kennedy III", as kept since r17), no journal_ref, no DOI. PMLR index: CoRL up to "CoRL 2025", no 2026 volume. OpenAlex W7139930553: arXiv location only. `docs/paper/refs.bib` has the same fields | yes |
| `jaccard1912distribution` | `refs.bib:732-741`. Jaccard. *New Phytologist* 11(2):37--50, 1912, doi 10.1111/j.1469-8137.1912.tb05611.x | Crossref: "THE DISTRIBUTION OF THE FLORA IN THE ALPINE ZONE." (upper case, with a footnote mark), Jaccard, Paul; *New Phytologist* 11(2) 37-50, issued 1912-02 (online 2006-05-05). OpenAlex: same | yes |
| `sagadeeva2021sliceline` | `refs.bib:176-183`. Sagadeeva, Boehm. "Proceedings of the 2021 International Conference on Management of Data (SIGMOD)", 2290--2299, 2021, doi 10.1145/3448016.3457323 | Crossref: same title, "Sagadeeva, Svetlana; Boehm, Matthias", container "Proceedings of the 2021 International Conference on Management of Data", pages 2290-2299, issued 2021-06-09. OpenAlex: same pages (author "Matthias Böehm"; Crossref and the ledger have "Boehm"). `docs/paper/refs.bib` has the same fields | yes |

Next to the scope, fetched again: `attaoui2024clustering` (Crossref: TOSEM 33(5):1-48, 2024, four authors, CC BY 4.0,
accepted 2024-01-15) and `fahmy2021hudd` (Crossref: *IEEE Transactions on Reliability* 70(4):1641-1657, 2021-12; arXiv
2002.00863v4 carries the DOI). Both match `refs.bib:258-282`.

## Build gate (measured, tectonic)

| Check | Base (dacf1307) | Final (this round) |
|---|---|---|
| Pages | 29 | 29 (no file under `docs/mock-paper/` changed) |
| "undefined" in `main.log` | 0 | 0 |
| Overfull / underfull boxes | 0 / 9 | 0 / 9 |
| Body ends / references start | page 9 / page 10 | page 9 / page 10 |
| Last body line on page 9 | 707.1 pt ("Proxy and simulator ...") | 707.1 pt |
| Appendix A starts | page 13 | page 13 |
| BibTeX log | no warning | no warning |

The text of the committed `docs/mock-paper/neurips/mock-paper-neurips.pdf` (34c4b2cc) is the same as a fresh build
(`pdftotext -layout` of both, `diff` exit 0), so it was not rebuilt or recommitted. The rendered entries for all seven
keys in this report were read on pages 10-12.

## Unverified

1. **Jaccard 1912 was not read again today.** Wiley's PDF (OpenAlex's only location) gave a Cloudflare 403. The
   archive.org scan that round 7 read is outside this round's sources. Row 5 rests on round 7 and round 9.
2. **Efron 1987's JASA text is still unread**, as in every round since r8 (OpenAlex: closed). Row 1 rests on the
   abstract and on Efron and Narasimhan 2020 for the name BCa.
3. **The published texts of Attaoui et al. and HUDD are still unread** (item 359). ORBilu failed TLS verification under
   two CA bundles. ACM was not retried.
4. **Swann et al. was read as arXiv HTML v2, not as a camera-ready CoRL 2026 version.** None exists in PMLR yet.
5. **SliceLine was read as its published abstract only.** The ACM full text is closed (OpenAlex `oa_status` closed).
6. **The numbers in r55's D48 clause** (P2, reversed ties, BCa [-0.0058, 0.0855]; two-stage [-0.0050, 0.1084]) were not
   rechecked. They are facts for the fact-check round, not citation claims.
7. **Ledger coverage.** `upstream-99p/docs/CITATION_AUDIT.md` has `sagadeeva2021sliceline` (L307, [corrected]) and Swann
   et al. (L104 and L339, [confirmed]). `efron1987better`, `jaccard1912distribution` and `liu2023reflect` are not in
   it, so their claims were checked against the sources named above.

## Commands

```bash
git fetch origin; git log --oneline -1 origin/main                     # dacf1307, at start and before the final build
git log --graph --oneline -40 origin/main                              # r40 commits f0f0a9ed, db6d2d06 on base 19351e90
git diff 19351e90..origin/main -- docs/mock-paper/neurips/main.tex docs/mock-paper/neurips/refs.bib
git diff -U0 19351e90..origin/main -- docs/mock-paper/neurips/main.tex | awk '...'   # added non-comment, non-blank lines: 23, no \cite
grep -n -o '\\cite[pt]\?...{...}' docs/mock-paper/neurips/main.tex     # 56 commands (53 \citep, 3 \citet); none spans lines
grep -n -i "jaccard\|swann\|sliceline\|sagadeeva\|dr\. vla" results/h21/cite-audit-neurips-2026122{0,1,4}-r3*.md r40   # four oldest
git diff -U0 012d44bc..a7aa9855 / a7aa9855..42a78fc0 / 42a78fc0..19351e90 -- main.tex | grep '\\cite'   # cites added between rounds
curl -sS https://api.crossref.org/works/{10.1080/01621459.1987.10478410,10.1111/j.1469-8137.1912.tb05611.x,10.1145/3448016.3457323,10.1145/3643671,10.1109/TR.2021.3074750}
curl -sS https://api.openalex.org/works/doi:{same five DOIs}
curl -sS -G https://api.openalex.org/works --data-urlencode "search=<Swann title>"; same for REFLECT
curl -sS "https://export.arxiv.org/api/query?id_list=2603.19183,2306.15724,2301.13506,2002.00863"
curl -sS -L https://arxiv.org/html/2603.19183v2                        # Sec. 1, 3.2, App. C.1 Eqs. 7-12, Eq. 13; "failur" x2
curl -sS https://proceedings.mlr.press/v229/liu23g.html                # citation_* meta and BibTeX
curl -sS https://proceedings.mlr.press/                                # CoRL volumes up to 2025
curl -sS https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1469-8137.1912.tb05611.x   # 403, Cloudflare; not retried
curl -sS https://orbilu.uni.lu/bitstream/10993/58139/1/DNNExplanation_EmpiricalEvaluation.pdf   # curl 60
python -I -c "urllib + certifi, same URL"                              # CERTIFICATE_VERIFY_FAILED; not retried unverified
python3 -I parse scripts in $TMPDIR/r41/py (Crossref fields, OpenAlex abstracts and locations, arXiv Atom, HTML text)
git archive HEAD docs/mock-paper/neurips docs/mock-paper/figures | tar -x -C $TMPDIR/r41/base/src
tectonic -X compile main.tex --keep-logs --outdir $TMPDIR/r41/base/out
pdfinfo; grep -ci undefined main.log; grep -c Overfull main.log; grep -c Underfull main.log; cat main.blg
pdftotext -bbox-layout -f 9 -l 9 main.pdf; pdftotext -layout -f 10 -l 13
pdftotext -layout docs/mock-paper/neurips/mock-paper-neurips.pdf; diff with the fresh build   # identical
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py   # ok, 45 files clean
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_configs.py          # 89 configs, 0 unresolved
```
