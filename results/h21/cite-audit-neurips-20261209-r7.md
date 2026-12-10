# Citation audit round 7: NeurIPS mock paper, Lane T text and round-6 open items, 2026-12-09

Scope: every change to `docs/mock-paper/neurips/main.tex` since round 5's fix commit 7166048, up to d6b2700. That
covers review round 10 (537a327), round 6's citation edits (369a424) and the Lane T text (c7437e5). Rounds 1-6
settled entries were not re-read. Line numbers are after this round's edit.

## Summary

- The Lane T change (c7437e5) added **no** `\cite` command. All the works it names are already cited at their first
  use in the body: TF++ at L240, PlanT 2.0 at L747, Holm at L791. None of its sentences needs a new citation.
- One Lane T sentence has an **unverified provenance claim**, which was **not edited**. L784 says the replay is "expert driving on
  Bench2Drive training routes". The plan says the same, but the code builds the replay from a "garage" route list.
  Bench2Drive's own training data are clips that its own expert recorded. See open item 1.
- Jaccard: **1912 verified from the full text and cited** at the definition (L368). The 1901 paper's metadata was
  confirmed, but its text could not be read.
- 67-of-100-pair draws: **no citation added**. I agree with round 6 about Politis and Romano and give a second
  reason. The "finite-population factor" could take Cochran 1977, but the book could not be read.
- Measured after the fix (comment lines excluded): 43 key uses, 38 distinct keys, 38 bib entries, 0 missing, 0 uncited.
  Build: tectonic exit 0, 19 pages, 0 overfull boxes, 0 "undefined" lines in `main.log`, no warnings in `main.blg`,
  0 `[?]` in `pdftotext` output.

## Task 1: changes since round 5, and every citation and outside-work claim in them

`git log --oneline -- docs/mock-paper/neurips/main.tex` since 7166048: 537a327 (review r10), 369a424 (round 6),
c7437e5 (Lane T), d6b2700 (merge).

- **537a327 (review r10).** The edits are the try count (261 to 264), a quote of H27's locked sentence, "unfitted" changed to
  "unsearched", and a header comment. None of them is a `\cite` or a claim about another work. Nothing to check.
- **369a424 (round 6).** Four citations: `field2007bootstrapping` L377, `efron1993introduction` L625,
  `efron1987better` L630 and `davison1997bootstrap` L631. Round 6 settled these and they were not re-read.
- **c7437e5 (Lane T).** No `\cite` added. The table below lists each sentence in it that names another work.

| Line | Text | Outside work | Citation | Verdict |
|---|---|---|---|---|
| 94-100 (abstract) | "PlanT 2.0 did not measurably improve ... TF++ failed 7.7 points less ... misses the corrected level of 0.025" | PlanT 2.0, TF++, Holm (as "corrected level") | none (abstract) | Fine. The abstract cites nothing anywhere. Each work is cited at its first use in the body. |
| 154-157 (contributions) | "passed on neither after correction for the two tests. On TF++ ..." | TF++, Holm | none | Fine. Same reason; TF++ is cited at L240. |
| 741 | "Lane T, on TF++, was frozen on 2026-12-06 ..." | TF++ | cited at L240 (`jaeger2023hidden`, `zimmerlin2024hidden`, settled) | supported |
| 782-786 | "TF++'s routes come from the 118 failing drives in its own top three caption groups ... Its replay is expert driving on Bench2Drive training routes ... learning rate is $3\times10^{-5}$" | Bench2Drive, expert (PDM-Lite, not named) | none at L784; Bench2Drive is cited at L852 | **Provenance unverified; not edited.** This is now the first body use of "Bench2Drive", and its citation sits 68 lines later. I did not move the citation or add one, because the claim it would support is unsettled (open item 1). The expert is not named, so it needs no source. |
| 789-791 | "the two lanes' H1 tests are Holm-corrected" | Holm | `holm1979simple` (settled R5) | supported, as a name |
| 802-806 (Figure caption) | "95% route-cluster bootstrap interval; circles PlanT 2.0 (Lane P), squares TF++ (Lane T)" | cluster bootstrap | covered by L377 (`field2007bootstrapping`, R6) | supported |
| 820-824 | "Because Lane P's H1 had already failed, Holm's method tests Lane T's at 0.025, and $p = 0.027$ misses it" | Holm | first use cited at L791 | Supported. With two tests, Holm's step-down tests a hypothesis at α/2 unless the other one was rejected first. Lane P's was not rejected (p 0.43), so Lane T's level is 0.025. The plan (`docs/prereg-closed-loop.md` section 7) fixes the procedure. |
| 826-831 | A1 and A3 rates, "descriptive and uncorrected" | none | — | internal |
| 864-870 | "For TF++, the targeted version's gain is as large as the untargeted ones'" | TF++ | cited at L240 | supported |
| 875-876, 965, 978 | Lane T H3 and H4 pending; "Two closed-loop lanes" | none | — | internal |
| 1265-1267 | "Lane P's failure leaves Lane T's H1 tested at 0.025" | Holm | cited at L1263 (R5) | supported (same reasoning as L822) |
| 1298 | timeline row | none | — | internal |

No sentence in the Lane T text describes a model, benchmark, training method, simulator or dataset in a way that
its existing citation does not cover, with one exception at L784.

## Task 2: keys checked against refs.bib and the ledger

Every key used in the changed text (`holm1979simple`, `field2007bootstrapping`, `efron1993introduction`,
`efron1987better`, `davison1997bootstrap`, and `jaeger2023hidden`/`zimmerlin2024hidden`/`gerstenecker2025plant2`/
`jia2024bench2drive` reached by first use) is in `refs.bib`. Each was verified in an earlier round: R4/R5 for Holm,
PlanT 2.0 and Bench2Drive (AUDIT line `bench2drive-dataset-protocol`), and R6 for the four statistics entries. Only
the new key `jaccard1912distribution` has no ledger line; its proposed line is below.

## Task 3a: Jaccard

**Cited: Jaccard 1912.** Paul Jaccard, "The Distribution of the Flora in the Alpine Zone", *New Phytologist*
11(2):37-50, 1912, DOI 10.1111/j.1469-8137.1912.tb05611.x.

- Crossref https://api.crossref.org/works/10.1111/j.1469-8137.1912.tb05611.x gives the title, Paul Jaccard, New
  Phytologist, volume 11, issue 2, pages 37-50, 1912-02 and the publisher Wiley.
- OpenAlex https://api.openalex.org/works/W2123402141 gives the same fields. It marks the work bronze open access, but the
  Wiley `pdfdirect` link returned a bot-check page.
- **Full text read** in the archive.org scan of New Phytologist vol. 11,
  https://archive.org/details/in.ernet.dli.2015.271400 (OCR text at
  https://archive.org/download/in.ernet.dli.2015.271400/2015.271400.New-Phytologist_djvu.txt). At the foot of p. 39:
  "The ratio of the number of species common to two districts ... to the total number of species collected in the
  two districts together ..., i.e., their coefficient of community". The footnote gives the formula as "Number of species common to the
  two districts / Total number of species in the two districts × 100". With districts as sets of species, this is
  |A ∩ B| / |A ∪ B|, which is the sentence at L368 ("the size of their intersection over the size of their union").
  **Supported.**
- Note on priority: an editor's footnote on p. 37 says the article "is translated from the French original (which
  appeared in the Revue générale des Sciences, 15th December, 1907)". The 1912 paper is therefore not the first
  statement of the coefficient.

**Not cited: Jaccard 1901.** "Étude comparative de la distribution florale dans une portion des Alpes et du Jura",
*Bulletin de la Société Vaudoise des Sciences Naturelles* 37:547-579, 1901.

- OpenAlex https://api.openalex.org/works/W2745750801 gives the title, Paul Jaccard, volume 37, pages 547-579 and 1901.
- DataCite https://api.datacite.org/dois/10.5169/seals-266450 gives the title, the author and 1901, and resolves to
  https://www.e-periodica.ch/digbib/view?pid=bsv-002:1901:37::790. Crossref has no record of this DOI.
- **Text not read.** The e-periodica PDF (`cntmng?pid=bsv-002:1901:37::790`) returned a "Verification required"
  page. The Biodiversity Heritage Library returned a Cloudflare block. The only archive.org scan of the Bulletin
  (`bulletindelasoc10natugoog`) is volume 38 (1902). So I cannot confirm that the 1901 paper defines the ratio,
  although it is the source most often named. I cited 1912 because it is the version I read. If someone reads the 1901
  pages, they can add it next to 1912 or replace 1912 with it.

**Placement.** The `\citep` is at the definition (L368), not at the first mention of the word "Jaccard" (L135, in the
introduction's contribution list, and L312). The citation supports the definition sentence, and round 6 and the task
both point to that sentence. Round 6 followed the same rule: Efron is cited at the first methods use, not in the abstract.

## Task 3b: the 67-of-100-pair draws (L593-601)

**Decision: no citation; I agree with round 6.** Round 6's reason was that Politis and Romano's subsampling result
needs b/n → 0, and here b/n = 0.67. A second reason makes it a poor fit even as a name: subsampling estimates the
sampling distribution of the statistic on the full sample (100 pairs). These draws estimate something else. They
are a reference set of 67-pair pools that the 67-pair fresh pool is compared against. The statistic is computed at
the subsample size and compared at that size, so the paper does not use subsampling theory at all.

The sentence that could take a citation is L600-601: "stretching their spread by the finite-population factor (1.74)".
The factor 1.74 = 1/sqrt(1 - 67/100) is the usual finite-population correction for sampling without replacement,
applied in reverse. The standard source is W. G. Cochran, *Sampling Techniques*, 3rd ed., Wiley, 1977.

- archive.org metadata (https://archive.org/metadata/samplingtechniqu0000coch_t4x6): "Sampling techniques",
  Cochran, William G., New York: Wiley, 1977, ISBN 047116240X.
- The text is lending-only. The search-inside endpoint returned "Item not available". OpenAlex found no record.

I did not read the section that defines the correction, so nothing was added. The paper also applies the factor to
a refit ratio, not to a mean. The correction is exact only for linear statistics such as a mean. The paper already
calls it a stretch for sensitivity and marks the m23 result as weak, so this is not a citation matter.

## Ledger line (new entry)

Proposed for `upstream-99p/docs/CITATION_AUDIT.md`, which is read-only here and was not edited:

```
| `jaccard-1912-community` | [confirmed] | Paul Jaccard, "The Distribution of the Flora in the Alpine Zone", New Phytologist 11(2):37-50, 1912, DOI 10.1111/j.1469-8137.1912.tb05611.x. Metadata agrees on Crossref and OpenAlex W2123402141. Full text read in the archive.org scan of vol. 11: p. 39 defines the "coefficient of community" as species common to two districts over the total species in both (x 100), i.e. intersection over union. A translation of a 1907 French article; the 1901 Bulletin SVSN 37:547-579 paper (DataCite 10.5169/seals-266450) was not read. Used for the Jaccard overlap's definition. | [1](https://api.crossref.org/works/10.1111/j.1469-8137.1912.tb05611.x) [2](https://openalex.org/W2123402141) [3](https://archive.org/details/in.ernet.dli.2015.271400) |
```

## Open items

1. **L784, "expert driving on Bench2Drive training routes" (Lane T replay).** The paper copies the plan
   (`docs/prereg-closed-loop.md:53`, "PDM-Lite routes on ordinary Bench2Drive training routes outside Town13").
   The code that built the arms says otherwise: the replay is "the garage routes after A1's" from
   `results/closed-loop/lists/garage-town12.txt` (`docs/research/experiments/closed-loop-s4/assemble.py:10-14`).
   Project notes call these "Town12 garage routes" (`docs/STATUS.md:196`, `docs/JOURNAL.md:509`). The garage is
   TF++'s code base, `autonomousvision/carla_garage`. Its leaderboard_2 README says "The routes for data collection are
   stored in data", and that folder has `50x38_Town12` with one subfolder per scenario type
   (https://api.github.com/repos/autonomousvision/carla_garage/contents/data?ref=leaderboard_2). Bench2Drive's README
   says its official training data are clips "collected by our strong world model based RL expert Think2Drive"
   (https://raw.githubusercontent.com/Thinklab-SJTU/Bench2Drive/main/README.md). Its repo also ships CARLA's
   `routes_training.xml` (https://api.github.com/repos/Thinklab-SJTU/Bench2Drive/contents/leaderboard/data).
   The list file lives on Savio and is not in this clone, so I cannot tell which description is right. **If the list
   comes from `carla_garage/data/50x38_Town12`**, the smallest fix is "Bench2Drive training routes" to "Town12
   training routes", which needs no new citation. **If it comes from Bench2Drive's `routes_training.xml`**, the words
   stand and `\citep{jia2024bench2drive}` should move to L784, its new first body use. Chris can settle this with
   `head garage-town12.txt`. I left the sentence unchanged because the next step is ambiguous.
2. **Jaccard 1901** was not read (bot checks). If someone reads it, they can add it next to 1912.
3. **Cochran 1977** for the finite-population factor was not read (lending-only). Add it only after reading the
   chapter-2 section on the correction.
4. Round 6's items 1 and 4 still stand: Clopper-Pearson is not used in main.tex, and the BCa attribution rests on
   Wikipedia.

## Edits

- `docs/mock-paper/neurips/refs.bib`: new entry `jaccard1912distribution` with a source comment.
- `docs/mock-paper/neurips/main.tex` L368: `~\citep{jaccard1912distribution}` after "The Jaccard overlap". No word changed.
- `docs/mock-paper/neurips/mock-paper-neurips.pdf`: rebuilt. The reference list now has "Paul Jaccard. The distribution of the
  flora in the alpine zone. New Phytologist, 11(2):37-50, 1912."

## Commands

```bash
git log --oneline -- docs/mock-paper/neurips/main.tex
git diff 7166048 369a424 -- docs/mock-paper/neurips/main.tex; git diff 369a424 HEAD -- docs/mock-paper/neurips/main.tex
grep -n 'cite[pt]' main.tex; grep -n 'TF++\|PlanT\|Bench2Drive\|PDM\|expert\|Jaccard' main.tex
grep -n 'bench2drive\|replay' docs/prereg-closed-loop.md; grep -n garage docs/research/experiments/closed-loop-s4/assemble.py docs/STATUS.md docs/JOURNAL.md
curl -s https://raw.githubusercontent.com/Thinklab-SJTU/Bench2Drive/main/README.md
curl -s https://raw.githubusercontent.com/autonomousvision/carla_garage/leaderboard_2/README.md
curl -s "https://api.github.com/repos/autonomousvision/carla_garage/contents/data?ref=leaderboard_2"
curl -s "https://api.github.com/repos/autonomousvision/carla_garage/contents/data/50x38_Town12?ref=leaderboard_2"
curl -s https://api.github.com/repos/Thinklab-SJTU/Bench2Drive/contents/leaderboard/data
curl -s https://api.crossref.org/works/10.1111/j.1469-8137.1912.tb05611.x
curl -s "https://api.openalex.org/works/doi:10.1111/j.1469-8137.1912.tb05611.x"
curl -sL https://archive.org/download/in.ernet.dli.2015.271400/2015.271400.New-Phytologist_djvu.txt   # p. 37-40
curl -s "https://api.openalex.org/works?search=étude comparative de la distribution florale"
curl -s https://api.datacite.org/dois/10.5169/seals-266450
curl -sL "https://www.e-periodica.ch/cntmng?pid=bsv-002:1901:37::790"          # bot check
curl -s "https://www.biodiversitylibrary.org/openurl?...volume=37&spage=547&date=1901"   # Cloudflare block
curl -sL https://archive.org/download/bulletindelasoc10natugoog/bulletindelasoc10natugoog_djvu.txt   # vol. 38 only
curl -s https://archive.org/metadata/samplingtechniqu0000coch_t4x6; curl -s ".../fulltext/inside.php?...q=finite population correction"   # not available
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np --keep-logs
grep -c -i overfull $TMPDIR/np/main.log; grep -c -i undefined $TMPDIR/np/main.log; grep -i warn $TMPDIR/np/main.blg
pdftotext $TMPDIR/np/main.pdf - | grep -c '\[?\]'
python3 -I -   # cite keys vs bib keys: 43 uses, 38 keys, 38 entries, 0 missing, 0 uncited
cp $TMPDIR/np/main.pdf mock-paper-neurips.pdf
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
```
