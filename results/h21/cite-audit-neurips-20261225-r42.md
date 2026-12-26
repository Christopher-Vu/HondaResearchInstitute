# Citation audit round 42: text changed since r41, and the four uses read longest ago, 2026-12-25

Scope: every `\citep`/`\citet`/`\cite` in `docs/mock-paper/neurips/` whose sentence changed since cite audit r41's base
dacf1307 (`git diff dacf1307..origin/main -- docs/mock-paper/neurips`; the changes are review r56's f53e8b8e and
9cbbf8c0 and fact check F5's 5a5106d9, 5a9fca6e and 6010fb78), every bib entry those uses name, and the four oldest uses
that no audit since r31 has re-read. Base is origin/main at 3de363be. Line numbers are at 3de363be. Branch
`lw/20261225-162919-8740`. Review r57 runs in parallel: see "Review r57" below for what had landed before the final
commit. `gaps/sealed/` and UniAD files were not opened.

Status: done.

## Counts

- **No `\cite` command is in a sentence changed since r41.** The diff has 14 hunks, 18 added and 13 removed printed lines,
  and no change to `refs.bib`. The changed sentences are the post hoc count 49 to 50 (`main.tex:719`, `:1143`, `:2270`,
  `:2531`, `:2665`), "at most about 0.27" (`:872`), the H27b caption (`:1662-1663`), the FullyBlocked clause (`:1737`),
  "D46 to D50" (`:1751`), the D50 paragraph (`:1772-1777`), the checklist's source folders (`:2570`) and checklist item 12
  (`:2737-2739`). I read each whole sentence, including its unchanged lines. None has a citation command.
- **One changed sentence makes a claim about citations.** Item 12 says "Every benchmark, simulator and driving model is
  cited, and the language model by its announcement page". F5 changed its second half. It is row 5 below.
- **4 citation uses are in scope**: the four oldest (see "How the four oldest were found"). With row 5 they give 5 rows:
  **5 supported, 0 unsupported, 0 wrong.** Rows 3 and 4 (Davison and Hinkley) rest on a secondary source for the name
  "basic", as since r16. The book is still unread, so they are also on the unverified list.
- **3 bib entries were checked**: `davison1997bootstrap`, `eyuboglu2022domino` and `deon2022spotlight`. All 3 match
  Crossref, OpenAlex and arXiv. Row 5 names no key. Its works are checked against `main.tex`'s own citation commands.
- **No file under `docs/mock-paper/` was edited.** Nothing was wrong, so there was nothing to fix.
- Build: 29 pages, 0 undefined references, 0 overfull and 8 underfull boxes. The body ends on page 9 (measured). The
  committed PDF's text is the same as a fresh build of 3de363be.

## Findings to read first

1. **Davison and Hinkley's book is still unread, so the name "basic" still rests on Hesterberg.** OpenAlex W4298872162
   gives the book as `oa_status` closed. Crossref has chapter 5 (doi 10.1017/CBO9780511802843.006, "Confidence
   Intervals", pp. 191-255) but no abstract. OpenAlex W4243328416 has the same chapter, closed, with no abstract. So no
   allowed source has the book's text. Hesterberg's arXiv 1411.5279v1, read today, p. 54: "the reverse bootstrap
   percentile interval, called “basic bootstrap confidence limits” in (Davison and Hinkley, 1997)". p. 5 gives the formula:
   "The reverse percentile interval is (2θ̂−q1−α/2 , 2θ̂− qα/2 )". That is what `results/h21/bca-floor/run.py:165-167`
   computes, and `tests/test_bca_floor.py:29` checks it against scipy's `method="basic"`. This is the arXiv preprint. r17
   read the same name in the published TAS text through PubMed Central (`refs.bib:681-686`), which is outside this
   round's sources.
2. **Hesterberg also supports `main.tex:1920`'s "corrected them for that bias" for the basic interval.** p. 55: "For
   applications with simple bias, like the left side of Figure 18, this interval behaves well. But when there is
   skewness ... it does exactly the wrong thing." The paper cites Davison for the name only. The second half fits its
   own later finding that both corrections overcorrect m23 (`main.tex:1928-1935`). That finding is measured, not cited.
3. **Domino and Spotlight were read in full text today. Round 36 had read only their abstracts.** In Domino's arXiv
   v3 PDF, p. 2 says "We present Domino, a novel SDM that uses cross-modal embeddings". p. 4 has "a framework for
   programmatically generating", and p. 5 "generating 1,235 slice discovery settings". In Spotlight's arXiv v2 PDF, p. 7
   says "the spotlight is general enough to work on a wide range of model architectures".
4. **Spotlight's published text was not read.** The FAccT version (ACM, pp. 1962-1981) is not open. OpenAlex
   W3182543254 lists only ACM and arXiv. OpenAlex's abstract differs from arXiv v2's in small ways ("in which the model
   performs poorly"; "and we verify its performance through quantitative experiments"). I take it to be the published
   abstract, and it supports the claim in the same words.
5. **Item 12's "every benchmark, simulator and driving model is cited" holds for every work it covers.** The paper also
   names CARLA's Leaderboard 2.0 twice without a citation of its own (`main.tex:2201`, `:2362`). It does not score on
   that benchmark. It uses two parts of its code: 8 scenario-runner classes, and the minimum-speed penalty that its
   runners keep. Item 12 already gives CARLA's code as MIT. So I judge the sentence supported. A citation for the
   leaderboard itself would need a source that this round's sources do not cover, so I did not look for one. This is a
   note for the next review, not a proposed edit.

## How the four oldest were found

Round 36 (2026-12-20) judged every use in the paper. r41 then took the four uses whose verdicts rested on reads older
than r36. For each use printed now, I took the last round that read the source's own words for that use's claim. I
grepped rounds 37 to 41 for each key and each work's name. Then I read the rows that matched:

- **Re-read after r36.** Round 37 read these sources for its uncited claims: Fail2Drive, SimLingo, TF++, UniAD, PlanT
  2.0, Bench2Drive and Gupta et al. (HTML or README, 2026-12-23). Round 38 read Crossref records for the r47 additions
  (2026-12-24). Rounds 39 to 41 read Attaoui et al., HUDD, REFLECT, SAFE, Swann et al. (both B7 uses), SliceLine,
  Jaccard and Efron 1987 (2026-12-24 and 25). Round 37's rows 27, 28 and 30 for the cluster bootstrap, Holm and
  Jaccard/Ward say "in refs.bib" or "As r36". They are not reads.
- **Oldest.** `davison1997bootstrap`'s two uses have never had the source's own words read. Every round that judged it
  used a secondary record for the name "basic": R `boot.ci`, the boot package, or Hesterberg. Round 36 used `boot.ci`
  on 2026-12-20, and no round since mentions Davison in a use table.
- **Next, tied.** The uses last read by r36 on 2026-12-20, and not since, are tied. I broke the tie by paper order.
  That gives Domino (`main.tex:227`) and Spotlight (`:228`).

| # | use | last read of the source for this claim, before today |
|---|---|---|
| 3 | `davison1997bootstrap`, `main.tex:1872` | never. Secondary only: `boot.ci` (r36, 2026-12-20), Hesterberg (r16 arXiv, r17 TAS) |
| 4 | `davison1997bootstrap`, `main.tex:1922` | as row 3 |
| 1 | `eyuboglu2022domino`, `main.tex:227` | r36, arXiv API abstract (2026-12-20). The PDF was read in r13 (2026-12-11) for the 1,235 settings |
| 2 | `deon2022spotlight`, `main.tex:228` | r36, arXiv API abstract and title (2026-12-20) |

**Still tied at r36 (2026-12-20), in paper order, for round 43**: `sohoni2020george` 229, `yenamandra2023facts` 231,
`wang2023infembed` 231, `plumb2023planespot` 232, `kim2024b2t` 233, `swann2026sparse` and `jin2026eventsae` 258 (the
"inspected and steered" claim; r41's row 3 was the statistics claim at 259), `motzkus2026driving` 262,
`babu2026depthwise` 265, `panda2026whatdotheysee` 266 (r36 quoted only its title), `tas2025words` 267, the five works
at 275, `zhang2023cat` and `do2026sphinx` 277 (r40 checked CAT's bib fields only), `ward1963hierarchical` 400,
`efron1979bootstrap` and `field2007bootstrapping` 531, `holm1979simple` 985 and 2190 (its step levels are secondary), and
`efron1987better` 1872 and 1921 (BCa). r41 read Efron's abstract again for the BCa name at 1804.

## Citation uses in scope

| # | file:line | key | claim | evidence (fetched 2026-12-25) | verdict |
|---|---|---|---|---|---|
| 1 | `main.tex:226-227`; also `:240-241` | `eyuboglu2022domino` | "Slice discovery finds groups of inputs on which a model performs poorly, often so that a person can name each group. Domino uses cross-modal embeddings"; later, "Domino was evaluated on 1,235 settings whose ground-truth slices were generated by a program" | arXiv API 2203.14960v3 abstract: SDMs "mine input data for slices on which a model performs poorly"; slices must be "coherent (i.e. united by a human-understandable concept)"; "we present Domino, an SDM that leverages cross-modal embeddings"; "a quantitative comparison of SDMs across 1,235 slice discovery settings". arXiv v3 PDF: p. 2, "We present Domino, a novel SDM that uses cross-modal embeddings to identify and describe the error slice"; p. 4, "we propose a framework for programmatically generating a large number of realistic slice discovery settings"; p. 5, "We instantiate our evaluation framework by generating 1,235 slice discovery settings". OpenAlex W4221146508 has the same abstract. Ledger `CITATION_AUDIT.md:135`, `:304` [corrected] (record) | supported |
| 2 | `main.tex:228` | `deon2022spotlight` | "Spotlight is a general method for deep models" | Title (Crossref 10.1145/3531146.3533240): "The Spotlight: A General Method for Discovering Systematic Errors in Deep Learning Models". OpenAlex W3182543254 abstract: "find contiguous regions in which the model performs poorly"; "a wide variety of existing models spanning computer vision, NLP, and recommender systems". arXiv 2107.00758v2 PDF, p. 7: "the spotlight is general enough to work on a wide range of model architectures"; p. 1: "similar inputs tend to have similar representations in the final hidden layer of a neural network". Ledger `CITATION_AUDIT.md:305` [corrected] (record) | supported |
| 3 | `main.tex:1869-1872` | `davison1997bootstrap` | "a coverage test withdrew a reading from bias-corrected and accelerated (BCa) and basic intervals~[Davison] , which had put it below" | **Book text not read** (OpenAlex closed; Crossref chapter 5 "Confidence Intervals", pp. 191-255, no abstract). Secondary, read today: Hesterberg, arXiv 1411.5279v1, p. 54, "the reverse bootstrap percentile interval, called “basic bootstrap confidence limits” in (Davison and Hinkley, 1997)"; p. 5, "(2θ̂−q1−α/2 , 2θ̂− qα/2 )". `bca-floor/run.py:165-167` computes `[2*point - high, 2*point - low]`. The withdrawal is the project's own result (`results/h21/interval-calibration/report.md`), not a claim about the book. Not in the ledger | supported (secondary for the name, as since r16); book unverified |
| 4 | `main.tex:1920-1922` | `davison1997bootstrap` | "A second check corrected them for that bias ... 1.44 (basic bootstrap~[Davison])" | As row 3 for the name. Hesterberg p. 55, on the same interval: "For applications with simple bias ... this interval behaves well", so "corrected for that bias" fits it. The 1.44 is measured (`results/h21/bca-floor/report.md`). It is a fact, not a citation claim, and was not rechecked | supported (secondary for the name); book unverified |
| 5 | `main.tex:2737-2739` (item 12) | none | "Every benchmark, simulator and driving model is cited, and the language model by its announcement page" | Printed citation commands at 3de363be. Benchmarks: Fail2Drive (`:162`, `:303`), Bench2Drive (`:346`, `:358`, `:1060`, `:2201`, `:2280`). Simulator: CARLA (`:306`). Driving models: SimLingo (`:321`), TF++ (`:334`, two keys), UniAD (`:344`, with Bench2Drive's version at `:346`), PlanT 2.0 (`:921`, `:2175`). Language model: Claude Opus 5.5 (`:483`, `anthropic2026opus55`, whose `refs.bib:809-814` entry is the page "Introducing Claude Opus 5.5" at anthropic.com/news, an announcement). No other language model is used (grep of the printed lines). CARLA's Leaderboard 2.0 is named at `:2201` and `:2362` with no citation of its own. It enters as code, not as a benchmark scored on (Finding 5) | supported (note: Leaderboard 2.0) |

**Next to the scope, not counted.** `efron1987better` shares the sentence at `main.tex:1872` with row 3, and it is on
the next round's list. Its claim is the BCa name, the same as r41's row 1, which rested on Efron's abstract and Efron and
Narasimhan 2020.

## Bib entries (all keys in scope)

| key | refs.bib | primary record (fetched 2026-12-25) | match |
|---|---|---|---|
| `eyuboglu2022domino` | `refs.bib:136-144`. Eight authors from Eyuboglu to Ré, ICLR 2022, eprint 2203.14960, url openreview `FPCMqjI0jXN` | arXiv API 2203.14960v3: same title, the same eight authors in the same order, comment "ICLR 2022 (Oral)", no journal_ref. OpenAlex W4221146508: `publishedVersion` at `openreview.net/forum?id=FPCMqjI0jXN`, source "International Conference on Learning Representations", 2022 | yes |
| `deon2022spotlight` | `refs.bib:148-157`. d'Eon, d'Eon, Wright, Leyton-Brown. FAccT 2022, 1962--1981, doi 10.1145/3531146.3533240, eprint 2107.00758 | Crossref: same title, "d'Eon, Greg; d'Eon, Jason; Wright, James R.; Leyton-Brown, Kevin", container "2022 ACM Conference on Fairness Accountability and Transparency", event "FAccT '22", pages 1962-1981, issued 2022-06-20. arXiv API 2107.00758v2: the same four authors and title | yes |
| `davison1997bootstrap` | `refs.bib:697-703`. Davison, Hinkley. Cambridge University Press, 1997, doi 10.1017/CBO9780511802843 | Crossref: monograph "Bootstrap Methods and their Application", "Davison, A. C.; Hinkley, D. V.", Cambridge University Press, issued 1997-10-28. OpenAlex W4298872162: same title, 1997, closed | yes |

The rendered entries for all three were read on pages 10-12 of the fresh build.

## Review r57

`git fetch origin` at 16:36 PST, and again at 16:38 PST just before the final commit: origin/main was still 3de363be both times, and
no review r57 commit had landed on it. So r57 had added no citation that this round could read. If r57 lands one later,
the next round's scope (`git diff 3de363be..origin/main`) will cover it.

## Build gate (measured, tectonic)

| Check | Base (3de363be) | Final (this round) |
|---|---|---|
| Pages | 29 | 29 (no file under `docs/mock-paper/` changed) |
| "undefined" in `main.log` | 0 | 0 |
| Overfull / underfull boxes | 0 / 8 | 0 / 8 |
| Body ends / references start | page 9 / page 10 | page 9 / page 10 |
| Last body line on page 9 | "Proxy and simulator ..." | same |
| Appendix A starts | page 13 | page 13 |
| BibTeX log | no warning | no warning |

The text of the committed `docs/mock-paper/neurips/mock-paper-neurips.pdf` (6010fb78) is the same as a fresh build
(`pdftotext -layout` of both, `diff` exit 0). So it was not rebuilt or recommitted. r41 had 9 underfull boxes and r56/F5
have 8. The change came with their edits, not with this round.

## Unverified

1. **Davison and Hinkley 1997 is still unread** (rows 3 and 4). It is closed in OpenAlex, and Crossref has no chapter
   abstract. The name "basic" rests on Hesterberg's arXiv preprint, read today, and on r17's read of the published TAS
   text, which was not repeated (PubMed Central is outside this round's sources).
2. **Spotlight's FAccT text is unread** (row 2). arXiv v2 (2021-10-16) and the OpenAlex abstract were read.
3. **Domino was read as arXiv v3**, the version after acceptance. The OpenReview camera-ready version was not opened.
4. **CARLA's Leaderboard 2.0 has no citation** (row 5, Finding 5). Whether it should have one is a judgment for the next
   review. I did not search for a source.
5. **Ledger coverage.** `upstream-99p/docs/CITATION_AUDIT.md` has Domino (L135, L304) and Spotlight (L305), both
   [corrected] for their records. It has no row for Davison and Hinkley. `docs/step0-trackA-findings.md` names none of
   the three.
6. **The numbers in rows 3 and 4** (the withdrawn reading, 1.54 and 1.44) were not rechecked. They are measured facts,
   for a fact-check round.

## Commands

```bash
git fetch origin; git log --oneline -3 origin/main                     # 3de363be at start and before the final commit
git log --oneline dacf1307..origin/main -- docs/mock-paper/neurips     # r56 f53e8b8e, 9cbbf8c0; F5 5a5106d9, 5a9fca6e, 6010fb78
git diff dacf1307..origin/main -- docs/mock-paper/neurips/main.tex docs/mock-paper/neurips/refs.bib
git diff -U0 dacf1307..origin/main -- docs/mock-paper/neurips/main.tex | awk '...'   # 14 hunks, 18 added / 13 removed printed lines, no \cite
sed -n '<range>p' docs/mock-paper/neurips/main.tex                     # each changed sentence read whole
python -I -c '<count \cite commands outside comments>'                 # 56 commands (53 \citep, 3 \citet), 63 key uses, 48 keys
python -I -c '<count each key and work name in r34..r41 reports>'      # four oldest
curl -sS "https://export.arxiv.org/api/query?id_list=2203.14960,2107.00758,1411.5279"
curl -sS https://api.crossref.org/works/{10.1145/3531146.3533240,10.1017/CBO9780511802843,10.1017/CBO9780511802843.006}
curl -sS https://api.openalex.org/works/doi:{same three DOIs}
curl -sS -G https://api.openalex.org/works --data-urlencode "search=Domino: Discovering Systematic Errors with Cross-Modal Embeddings"
curl -sS -L https://arxiv.org/pdf/{2203.14960v3,2107.00758v2,1411.5279v1}; pdftotext -layout   # page-split greps
python3 -I $TMPDIR/r42/py/show.py $TMPDIR/r42/dl                       # Crossref fields, OpenAlex abstracts, arXiv Atom
grep -n -i 'domino\|spotlight\|davison\|hinkley' upstream-99p/docs/CITATION_AUDIT.md docs/step0-trackA-findings.md
git archive HEAD docs/mock-paper/neurips docs/mock-paper/figures | tar -x -C $TMPDIR/r42/base/src
tectonic -X compile main.tex --keep-logs --outdir $TMPDIR/r42/base/out
pdfinfo; grep -ci undefined main.log; grep -c Overfull main.log; grep -c Underfull main.log; cat main.blg
pdftotext -layout docs/mock-paper/neurips/mock-paper-neurips.pdf; diff with the fresh build   # identical
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q tests/test_bca_floor.py
```
