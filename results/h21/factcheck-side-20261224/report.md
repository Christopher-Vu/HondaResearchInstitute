Supported 222 / wrong 17 / unsupported 3 (recount.py: 242 claims; side mock 140, poster 26, research page 76).
# Fact check F4: the side mock paper, the poster and the research page

Post hoc, descriptive. Branch lw/20261224-052415-18150, base 42a78fc0. Review r50 checked the NeurIPS mock only, so this
check covers the three documents it left out:

- **Side mock:** `docs/mock-paper/main.tex`. It was last changed in 07583ffb (2026-12-07), so it is the oldest of the three.
- **Poster:** `poster/poster-v3.html`, with its three inlined figures.
- **Research page:** `dashboard/src/app/research/page.tsx`, the seven components it renders (`dashboard/src/components/research/`) and
  their data files (`dashboard/src/data/final-read.json`, `transfer.json`, `closed-loop.json`, `method-search.json`).

Every number and every claim about a result is judged against the file that decides it. **S** means supported, **W** wrong
and **U** unsupported. The method and format follow the last check (`results/h21/factcheck-mock-body-20261220/`):

- A claim is one printed statement, and it can hold several numbers.
- A number is S when the source value rounds to it at the printed precision.
- `recount.py` reads the three documents as they were at 42a78fc0. Before it judges a claim, it asserts that the printed
  needle is on the named line.

I edited only `docs/mock-paper/main.tex` and its built PDF. The poster and the research page are public, so they are not
edited, and the exact replacement text for Jerry is below. Nothing under `docs/mock-paper/neurips/`, `docs/paper/` or
`gaps/sealed/` was edited, and no UniAD data file was read. From `docs/paper/` only `fig-chance.tex` was read, because
main.tex prints that figure.

## Counts

| Document | Claims | S | W | U |
|---|---:|---:|---:|---:|
| Side mock (`docs/mock-paper/main.tex`) | 140 | 127 | 11 | 2 |
| Poster (`poster/poster-v3.html`) | 26 | 25 | 1 | 0 |
| Research page (page, components, data) | 76 | 70 | 5 | 1 |
| **Total** | **242** | **222** | **17** | **3** |

No printed number is wrong against its source. All 17 W and 3 U are worded claims:

- Four overclaim: "the only row", "everywhere", "on every model" and "tie", where the infraction log, SimLingo's named units,
  H28 or m23 say otherwise.
- Three say that UniAD was blind as a whole. Only its test pool was: a seed-24 dev screen was driven and partly seen before
  the tag (`docs/prereg-views.md:74-76`). The NeurIPS mock made this fix in r22, concern 143.
- Five are stale lines in the side mock, which predates Lane T, H4, cite audit r3 and H28.
- The rest state a null as an absence, or make an inference that no source tests.

## What the task asked to watch

- **Captions "on every model" or "on fresh seeds".** H28 reads `not_shown`: +0.021 [-0.027, 0.062], `results/h28/read-s27-31.json`.
  - The poster is right: "every test pool" (83, 1309), plus the H28 interval at 747.
  - The research page's intro (110) and its Transfer item (116) are right.
  - Two places are wrong. The side mock's heading "ranks above behaviour everywhere" (254) was true of Table 2's six columns only.
    It is false on SimLingo's named units (+0.069 [-0.000, 0.146], `comparison-table.md:83`) and on fresh seeds. The research
    page's clip title "Only the caption method stays ahead on every model" (`ThreeModelsClip.tsx:133`) is wrong for the same
    reason. The poster's identical headline was narrowed in 62acaeec.
- **The withdrawn H28 ranking explanation (3e91046b).** It is not in any of the three documents. A grep for "rank them badly",
  "find the groups" and 3e91046b over all three finds nothing.
- **The one-unit caveat.**
  - H27b: the poster says "one failure type carries it" (1008). The research page says the high reading "rests on 6 failures
    with pedestrians on the road: without that type m23 scores 1.2×, a check added afterwards" (`Transfer.tsx:112`). Both are S
    (`results/h21/h27b-check-20261224/report.md:11`, R 1.21).
  - H28: neither public page names the units the lead needs (CustomObstacles, FullyBlocked). That is not wrong, because they
    report `not_shown`.
  - The side mock names no fresh-seed pool apart from H28's one line, which the fix added.
- **H27b "high" and its limits.** The research page gives all of them (`Transfer.tsx:112`): 2.2× [1.1×, 2.3×], high under a rule
  locked before the drives, carried by one type (1.2× without it, post hoc), m23 not shown to beat behaviour (+0.048
  [-0.022, +0.110]), and nothing about other models or about search inflation. The poster gives "read high, but one failure
  type carries it". Its README says the card has no room for the rest. The side mock does not mention H27b. All are S.
- **Method and post hoc counts.**
  - The side mock prints 216 to 219 and "3 of 219" at the tag (S, `docs/prereg-views.md:87`).
  - The research page prints 242 methods after j28-j39 and 325 when the search stopped on 2026-12-14 (S).
  - None of the three prints a post hoc count, so the NeurIPS mock's 45 does not need to match anything here.

## W and U, with the fix or the proposal

Side mock lines are main.tex at 42a78fc0. Every fix carries a `% fact check 2026-12-24` comment that names its source.

| Where | Printed | Verdict | Source and value | Done |
|---|---|---|---|---|
| main.tex:69-70 (abstract) | "one, UniAD, stayed blind until a pre-registered read" | W | Only the test pool stayed blind. The seed-24 dev screen was seen before the tag (`docs/prereg-views.md:74-76`; JOURNAL 2026-11-19) | Fixed: "the test pool of the third, UniAD, stayed blind" |
| main.tex:68 (abstract) | "the only row that ranks above behaviour is a pre-registered caption row" | W | B3-infraction is also above on UniAD primary, +0.015 [0.002, 0.042] (`comparison-table.md:17`). Section 3 of the same file says so | Fixed: "...and of the other rows only the infraction log does, by a small margin" |
| main.tex:72 (abstract) | "no row clearly beats random groups, because the scores sit at the bottom of the metric's range" | U | `results/h21/chance-floor/report.md` gives no cause | Fixed: "because" cut to "and" |
| main.tex:111-112 | "No method or person read its outcomes before the comparison plan was fixed" | W | As at 69. The screen's coverage and two rule units were seen | Fixed: "its test-pool outcomes", plus one sentence on the seed-24 screen |
| main.tex:135-136 | "before any UniAD outcome was read" | W | As at 69 | Fixed: "before any UniAD test-pool outcome was read" |
| main.tex:254 (heading) | "The caption row ranks above behaviour everywhere" | W | True for the six final columns. Not on SimLingo named units (+0.069 [-0.000, 0.146]). On fresh seeds H28 is `not_shown` (+0.021 [-0.027, 0.062]) | Fixed: "in every column", plus an H28 sentence |
| main.tex:381-382 | "The second lane (TransFuser++) has not been read" | W | Lane T was scored on 2026-12-09: A2 79.8% against A0 87.4%, +7.7 [0.0, 16.3], p 0.027 against the Holm level 0.025 (`score-T.json`, `holm.json`) | Fixed: Lane T's result in two sentences |
| main.tex:386 | "(No citation for it has been checked yet.)" | W | Cite audit r3 (2026-12-09) checked arXiv 2511.07292 (`cite-audit-neurips-20261209-r3.md:21`) | Fixed: `\cite{gerstenecker2025plant2}`, with the bibliography switched (below) |
| main.tex:460 | "the only method that ranks above behaviour on the blind model" | W | As at 68 | Fixed, and H28 named |
| main.tex:498 | "so their development leads are inflated" | U | The one test reads no conclusion: +0.042, -0.058, +0.008, mixed signs (`results/h21/selection-inflation/report.md:15-17`) | Fixed: "may be inflated", with the three values |
| main.tex:505 | "The closed-loop result is one lane" | W | Two lanes are scored (`score-P.json`, `score-T.json`) | Fixed |
| main.tex:506-507 | "The TransFuser++ lane, the Bench2Drive check (H4) ... are not yet read" | W | Both are read. H4 for Lane P: -1.39 [-3.81, 1.01], lower bound -3.42, not non-inferior. For Lane T: +1.88 [-1.83, 5.30], non-inferior. Both are post hoc rescores (`checks-*-fixed.json`) | Fixed. "Second training seed not yet read" stays (S: no seed-2 score in `results/closed-loop/`) |
| main.tex:546 (timeline) | "Open: Lane T (TransFuser++) closed-loop read; H4 on Bench2Drive" | W | As at 381 and 506 | Fixed: replaced by a 2026-12-09 Lane T row. A 2026-12-24 H28 row was added |
| poster-v3.html:73 | "**UniAD** blind until a pre-registered read" | W | As at main.tex:69 | Proposal P1 |
| page.tsx:23 (timeline) | "Plan tagged as views-prereg-v1, before any UniAD outcome was read." | W | As at main.tex:135 | Proposal R1 |
| page.tsx:31 (timeline) | "targeted retraining did not help" | W | H1 is a tie, +1.0 [-4.1, 8.0]. The plan's words for a tie are "did not measurably change failures" (`docs/prereg-closed-loop.md:189`). The page's own intro says "measurably" | Proposal R2 |
| BlindModelClip.tsx:16 (title) | "Activation methods tie behaviour monitoring on the blind model" | W | m23 is below behaviour, -0.009 [-0.025, -0.002] (`comparison-table.md:15`). The caption under the title says that the finalist trails | Proposal R3 |
| ThreeModelsClip.tsx:133 (title) | "Only the caption method stays ahead on every model" | W | As at main.tex:254. The poster's same headline became "every test pool" in 62acaeec | Proposal R4 |
| MethodSearch.tsx:72 | "A better clustering recipe is not what the activation methods were missing on the blind model." | U | None of j28-j39 was scored on UniAD. These are top-10 scores on the H21b dev pool (`VARIANTS.md:1528-1550`) | Proposal R5 |
| MethodSearch.tsx:84 | "A claim needs a method frozen in advance and scored on routes that no method was tuned on, and none exist yet." | W | Stale since 2026-12-08. Frozen m23 was scored on fresh seeds (H27 `read.json`, H27b `results.json`), and captions on H28 | Proposal R6 |

**One further fix in the side mock (not a result claim).** main.tex read `docs/paper/refs.bib`. That file still prints
Zimmerlin et al. as CVPRW 2024 and Swann et al. with "Venue per the authors' repository". Cite audits replaced both in
`docs/mock-paper/neurips/refs.bib`: Zimmerlin is an arXiv technical report, since none of the 78 CVPR 2024 workshop
proceedings lists it, and Swann is CoRL 2026, to appear. The old file also has no PlanT 2.0 entry. The side mock now reads
the checked NeurIPS bib (`\bibliography{neurips/refs}`). It only reads that file and does not edit it. All nine keys it
cited before are in it.

## Fixes made to `docs/mock-paper/main.tex`

`recount.py`'s last part checks the working-tree file:

- every fix is present, and its numbers equal the source;
- none of the 11 wrong phrases is left.

| Fix | Text | Numbers against sources |
|---|---|---|
| abstract: caption and the infraction log rank above behaviour on UniAD | present | agrees |
| abstract: "because" cut | present | agrees |
| abstract: UniAD's test pool stayed blind | present | agrees |
| Section 1: no one read its test-pool outcomes; the seed-24 screen named | present | agrees |
| Section 1: tagged before any UniAD test-pool outcome | present | agrees |
| Section 3 heading "in every column"; H28 +0.021 [-0.027, 0.062] | present | agrees |
| Section 5: Lane T 79.8% vs 87.4%, +7.7 [0.0, 16.3], p = 0.027, level 0.025 | present | agrees |
| Section 5: PlanT 2.0 cited | present | agrees |
| Section 6: caption and the infraction log; H28 named | present | agrees |
| Limitations: inflation "may be"; +0.042, -0.058, +0.008 | present | agrees |
| Limitations: H4 Lane T +1.9 [-1.8, 5.3]; Lane P -1.4 [-3.8, 1.0], bound -3.4 | present | agrees |
| Timeline: 2026-12-09 Lane T row replaces the Open row; 2026-12-24 H28 row | present | agrees |
| Bibliography: the checked NeurIPS refs.bib | present | agrees |

**Build** (tectonic, measured):

| Check | Base | Fixed |
|---|---|---|
| Pages | 8 | 9 |
| "undefined" in `main.log` | 0 | 0 |
| Overfull boxes | 0 | 0 |
| Underfull boxes | 2 | 2 |

The two underfull boxes are the same Table 1 cells as at base. Every page was looked at as an image. `docs/mock-paper/mock-paper.pdf` is the new build.

## Proposals for the public pages (for Jerry; not applied)

Each item gives the exact old text and the exact new text.

**P1. `poster/poster-v3.html:73`.** Only the test pool was blind (`docs/prereg-views.md:74-76`).

Old:

```html
<li><b>UniAD</b> blind until a <span style="white-space:nowrap">pre-registered</span> read</li>
```

New:

```html
<li><b>UniAD</b>'s test pool blind until a <span style="white-space:nowrap">pre-registered</span> read</li>
```

The line is about 5 characters longer, so check the line wrap before you export again.

**R1. `dashboard/src/app/research/page.tsx:23`.**

Old:

```tsx
{ date: "2026-11-19", event: "Plan tagged as views-prereg-v1, before any UniAD outcome was read." },
```

New:

```tsx
{ date: "2026-11-19", event: "Plan tagged as views-prereg-v1, before any UniAD test-pool outcome was read." },
```

**R2. `dashboard/src/app/research/page.tsx:31`.**

Old:

```tsx
{ date: "2026-12-06", event: "PlanT 2.0 retraining test read once: targeted retraining did not help." },
```

New:

```tsx
{ date: "2026-12-06", event: "PlanT 2.0 retraining test read once: targeted retraining did not measurably help." },
```

**R3. `dashboard/src/components/research/BlindModelClip.tsx:16`.**

Old:

```tsx
title="Activation methods tie behaviour monitoring on the blind model"
```

New:

```tsx
title="No activation method beats behaviour monitoring on the blind model"
```

**R4. `dashboard/src/components/research/ThreeModelsClip.tsx:133` and the caption at :143-144.**

Old title:

```tsx
title="Only the caption method stays ahead on every model"
```

New title:

```tsx
title="Only the caption method stays ahead on every model's test pool"
```

Old caption:

```
Lead over behaviour monitoring on primary units, with 95% intervals. SimLingo and TransFuser++ outcomes were read
during development; UniAD is the blind read and Pooled combines all three.
```

New caption:

```
Lead over behaviour monitoring on primary units, with 95% intervals. SimLingo and TransFuser++ outcomes were read
during development; UniAD is the blind read and Pooled combines all three. On five fresh SimLingo seeds, not
plotted, the caption method's lead is not shown again.
```

**R5. `dashboard/src/components/research/MethodSearch.tsx:72`.** This also names the metric, since these are top-10 scores
(`VARIANTS.md:1534`), while the final table uses the rank average.

Old:

```
Ten different ways of reading the same activations score between 0.149 and 0.327 overall, all below the finalist's 0.395. A better clustering recipe is not what the activation methods were missing on the blind model.
```

New:

```
Ten different ways of reading the same activations score between 0.149 and 0.327 overall on the top-10 score, all below the finalist's 0.395. None of them was scored on the blind model.
```

**R6. `dashboard/src/components/research/MethodSearch.tsx:84`.** Change only the last sentence of the template string.

Old:

```
A claim needs a method frozen in advance and scored on routes that no method was tuned on, and none exist yet.
```

New:

```
A claim needs a method frozen in advance and scored on routes that no method was tuned on, and none of these ten has been.
```

**Optional, no verdict.** These close gaps and do not fix errors.

- R7: add a timeline row after page.tsx:36. The intro mentions H28, but the timeline stops at H27b.

  ```tsx
  { date: "2026-12-24", event: "Captions read once on five fresh SimLingo seeds under a locked plan: the lead over behaviour monitoring is not shown again." },
  ```

- R8: add an item to `OPEN` (page.tsx:39-44). This is r50's open item.

  ```tsx
  "A second test of the caption method on fresh drives of TransFuser++ or UniAD; none exists yet.",
  ```

`dashboard/tests/*.mjs` check data against sources and do not check these strings. All 22 pass at base.

## Cross-checks

- **Poster figures.** I ran `docs/mock-paper/figures/make_figures.py` again into a temporary folder. Its own checks assert
  every plotted string against its source line. The paths, marks and text of all three new SVGs equal the copies inlined in
  `poster-v3.html`. The 28 forest intervals equal `comparison-table.md` (interim table for SimLingo and TF++, final table for
  UniAD and pooled). The regenerated `transfer.json` rows equal the committed ones.
- **Research-page data.** I recounted `final-read.json` (42 cells, 6 behaviour scores, 6 development cells, 5 chance shares),
  `transfer.json` (16 ratios, H27, H27b and H28 copies), `closed-loop.json` (arms, comparisons, infractions, Holm levels) and
  `method-search.json` (10 rows against `VARIANTS.md`) against the sources. All agree. The dashboard's own tests also pass
  (`node --test`, 22 of 22).
- **Side mock Table 2 and Figure 1.** All 42 cells and 6 behaviour scores equal `comparison-table.md:12-19`. Bold falls
  exactly on the intervals that exclude 0. Figure 1's panel A dots and both floors equal `chance.json`.

## Unverified

- That no H28 frame was exported or captioned before its plan's commit. `results/h28/check.md` records the times: the plan
  at 01:34:46 and frames from 01:38. The research page's "plan locked before any frame was described" rests on that record.
- Both public pages state blindness in other words too. The poster says "compared with one blind model" (32), and the
  page says "the blind model" throughout. I read these as shorthand for the test pool, as `comparison-table.md` and
  `research/findings.md` use it, and did not flag them.
- The side mock's timeline dates for 2026-11-06 (f2d-prereg-v1) and 2026-11-17 (f2d-freeze-1) are judged against
  `docs/paper/prereg.tex`. f2d-prereg-v1 is not in this clone. f2d-freeze-1 was tagged at 2026-11-16 23:03 PT, which is
  07:03 UTC on 11-17.
- Several test-pool caption checks stay open, as r50 says (concerns 320 and 333). These are whether the SimLingo
  test-pool lead rests on one unit, and the caption top-10 score on the test pools. Neither is printed here.
- `python -m pytest -q`: 1,419 passed and 3 failed, all in `tests/test_savio_runtime.py`. They fail because the sandbox
  blocks binding a local port ("no free port to hold", "No free port block for CARLA") and writing to `/tmp` ("mkdtemp
  failed ... Operation not permitted"). No code they test was touched. STATUS records that these Linux-only tests pass on
  Savio.

## Commands

```bash
cd ~/autoresearch-local/wt/20261224-052415-18150
PYTHONPATH=src /opt/miniconda3/bin/python results/h21/factcheck-side-20261224/recount.py > results/h21/factcheck-side-20261224/recount.txt
(cd dashboard && node --test tests/final-read.test.mjs tests/transfer.test.mjs tests/closed-loop.test.mjs tests/method-search.test.mjs)
cd docs/mock-paper && tectonic -X compile main.tex --keep-logs --outdir <dir>   # outside the sandbox: it fetches size11.clo
grep -c -i undefined <dir>/main.log; grep -c Overfull <dir>/main.log; cp <dir>/main.pdf mock-paper.pdf
cd ../.. && PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
PYTHONPATH=src /opt/miniconda3/bin/python -m pytest -q
```

## Every claim (output of recount.py)

| document | file:line | claim | printed | source value | source | verdict | note |
|---|---|---|---|---|---|---|---|
| TEX | main.tex:65 | two models used to develop methods; UniAD stayed blind until a pre-registered read | stayed blind until a pre-registered read | only UniAD's test pool stayed blind; its seed-24 dev screen was driven and partly seen before the tag | docs/prereg-views.md:74-76 (UniAD's test pool blind until the tag; seed-24 screen a dev pool); docs/JOURNAL.md:4954 | W | the NeurIPS mock made the same fix in r22 (concern 143) |
| TEX | main.tex:68 | UniAD final read: routes, failing | ['1,198', '837'] | [1198, 837] | docs/research/comparison-table.md:5-6 | S |  |
| TEX | main.tex:68 | on UniAD the only row that ranks above behaviour is the caption row | the only row that ranks above behaviour | rows above on UniAD primary: ['caption', 'B3-infraction']; B3-infraction [0.015, 0.002, 0.042] | docs/research/comparison-table.md:12,17 | W | the infraction log also ranks above behaviour on UniAD (Table 2, §3) |
| TEX | main.tex:69 | caption minus B3-behaviour, UniAD primary | ['+0.048', '0.010', '0.114'] | [0.048, 0.01, 0.114] | docs/research/comparison-table.md:12 | S |  |
| TEX | main.tex:70 | no activation method shown above behaviour; ties allow sizeable leads | No activation method is shown | none above in UniAD primary; upper ends [0.138, 0.16, -0.002, 0.003, 0.005] | docs/research/comparison-table.md:13-18 | S |  |
| TEX | main.tex:72 | post hoc: on UniAD no row clearly beats random groups | no row clearly beats random groups | query-mean and caption shares' 95% intervals contain the bar 0.003125; no other cell within it | results/h21/chance-floor/chance.json multiplicity | S |  |
| TEX | main.tex:72 | ... because the scores sit at the bottom of the metric's range | because the scores sit at the bottom | the chance report gives no cause; scores 0.013-0.078 of 1 are the bottom of the range, but 'because' is not tested | results/h21/chance-floor/report.md | U | causal word with no source; fixed to 'and' |
| TEX | main.tex:73 | the results await an independent rescore | await an independent rescore | results/h21/rescore-final/report.md:93-96 | results/h21/rescore-final/report.md | S |  |
| TEX | main.tex:77 | Lane P: 34 targeted routes; A2 87.1% against A0 88.0% | ['34', '87.1', '88.0'] | [34, 87.0588, 88.0392] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:78 | Lane P H1, A0 - A2 (points) | ['+1.0', '-4.1', '8.0'] | [0.9804, -4.1176, 8.0392] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:79 | retraining (PlanT) on the found failures did not measurably help | did not measurably help | H1 passes False | results/closed-loop/holm.json | S |  |
| TEX | main.tex:98 | Fail2Drive: 100 pairs over 17 scenario types | 100 pairs over 17 scenario types | results/h21/cite-audit-neurips-20261209-r3.md:20 | results/h21/cite-audit-neurips-20261209-r3.md | S |  |
| TEX | main.tex:102 | rule: 1.5 times as often, at least 5 failing | 1.5 | docs/prereg-views.md:190-191 | docs/prereg-views.md | S |  |
| TEX | main.tex:104 | primary = admitted minus Wall; finalists gained mostly through Wall on dev data | Wall | docs/research/comparison-table.md:91 | docs/research/comparison-table.md | S |  |
| TEX | main.tex:108 | SimLingo and TF++ outcomes read before scoring | were used in development | comparison-table.md:67 footnote 1 | docs/research/comparison-table.md | S |  |
| TEX | main.tex:111 | no method or person read UniAD's outcomes before the plan was fixed | No method or person read its outcomes | the seed-24 dev screen's coverage and two rule units were seen before the tag; the test pool was not | docs/prereg-views.md:74-76 (UniAD's test pool blind until the tag; seed-24 screen a dev pool); docs/JOURNAL.md:4954 | W |  |
| TEX | main.tex:118 | metric: best Jaccard over first k axes, k = 1..10, averaged; mean over units | 10 | docs/research/comparison-table.md:47-48 | docs/research/comparison-table.md | S |  |
| TEX | main.tex:128 | pair bootstrap, 2,000 draws, 95% interval | 2,000 | docs/research/comparison-table.md:48 | docs/research/comparison-table.md | S |  |
| TEX | main.tex:135 | views-prereg-v1 tagged 2026-11-19 | views-prereg-v1 | 2026-11-19 | git tag views-prereg-v1 | S |  |
| TEX | main.tex:135 | ... before any UniAD outcome was read | before any UniAD outcome was read | before any UniAD test-pool outcome; the seed-24 screen came first | docs/prereg-views.md:74-76 (UniAD's test pool blind until the tag; seed-24 screen a dev pool); docs/JOURNAL.md:4954 | W |  |
| TEX | main.tex:138 | three new rows took the try count from 216 to 219 | 216 | docs/prereg-views.md:87 | docs/prereg-views.md | S |  |
| TEX | main.tex:139 | plan named an interim and a final UniAD read, final is the result of record | result of record | docs/research/comparison-table.md:44 | docs/research/comparison-table.md | S |  |
| TEX | main.tex:146 | eight rows: five read activations, two fleet logs, one frames | eight rows | Table 1 lists caption, query-mean, img-mean, m23, m40, B3-behaviour, B3-infraction, B7-pool | docs/research/comparison-table.md:55-62 | S |  |
| TEX | main.tex:151 | m03: 32 principal components, Ward tree, cuts 2, 3 and 5, up to 10 axes | 32 | docs/prereg-fail2drive.md:213 | docs/prereg-fail2drive.md | S | cuts 2, 3, 5 and the 10-axis cap: src/discovery/j108_topics.py:15 (prior check) |
| TEX | main.tex:165 | caption: last 4 front-camera frames, Claude Opus 5.5 | 4 | docs/prereg-views.md:113-126 | docs/prereg-views.md | S |  |
| TEX | main.tex:167 | caption: 6 grouping runs, at most 10 modes, score the median over runs | 6 independent runs | docs/prereg-views.md:126-129 | docs/prereg-views.md | S |  |
| TEX | main.tex:170 | query-mean averaged over the 12.5 s window | 12.5 | docs/prereg-views.md:103 | docs/prereg-views.md | S |  |
| TEX | main.tex:172 | img-mean: SimLingo layer 10 | layer 10 | docs/prereg-views.md:49 | docs/prereg-views.md | S |  |
| TEX | main.tex:174 | m23: layer 8, 50-frame window pooled with the whole-route mean | layer 8 | docs/prereg-fail2drive.md:213 | docs/prereg-fail2drive.md | S |  |
| TEX | main.tex:177 | m40: 64 components at layer 8, whole-route layer 20 | 64 | docs/prereg-fail2drive.md:215 | docs/prereg-fail2drive.md | S |  |
| TEX | main.tex:179 | B3-behaviour: speed and acceleration, last 6 frames and route, infraction counts | last 6 | docs/prereg-fail2drive.md:133-207 | docs/prereg-fail2drive.md | S |  |
| TEX | main.tex:187 | finalists frozen on SimLingo before any held-out model was read | frozen on SimLingo | research/findings.md:23 | research/findings.md | S | freeze tag f2d-freeze-1 2026-11-16 23:03 PT precedes the TF++ read |
| TEX | main.tex:198 | final read covers 1,198 of 1,200 routes, 837 fail | ['1,198', '1,200', '837'] | [1198, 1200, 837] | docs/research/comparison-table.md:5-6 | S |  |
| TEX | main.tex:200 | PedestriansOnRoad 16 of 30 vs none | ['16', '30'] | [16, 30] | docs/research/comparison-table.md:7 | S |  |
| TEX | main.tex:201 | RightConstruction 11 of 30 vs 6 of 30; FullyBlocked out at 1.43 | ['11', '6', '1.43'] | [11, 6, 1.43] | docs/research/comparison-table.md:7-8 | S |  |
| TEX | main.tex:205 | two primary units hold 27 of 837 failing routes | ['27', '837'] | [27, 837] | docs/research/comparison-table.md:7 | S |  |
| TEX | main.tex:220 | Table 2 row caption: 6 cells, bold iff the interval excludes 0 | 18 numbers | match | docs/research/comparison-table.md:12 | S |  |
| TEX | main.tex:223 | Table 2 row query-mean: 6 cells, bold iff the interval excludes 0 | 18 numbers | match | docs/research/comparison-table.md:13 | S |  |
| TEX | main.tex:226 | Table 2 row img-mean: 6 cells, bold iff the interval excludes 0 | 18 numbers | match | docs/research/comparison-table.md:14 | S |  |
| TEX | main.tex:229 | Table 2 row m23: 6 cells, bold iff the interval excludes 0 | 18 numbers | match | docs/research/comparison-table.md:15 | S |  |
| TEX | main.tex:232 | Table 2 row m40: 6 cells, bold iff the interval excludes 0 | 18 numbers | match | docs/research/comparison-table.md:16 | S |  |
| TEX | main.tex:235 | Table 2 row B3-infraction: 6 cells, bold iff the interval excludes 0 | 18 numbers | match | docs/research/comparison-table.md:17 | S |  |
| TEX | main.tex:238 | Table 2 row B7-pool: 6 cells, bold iff the interval excludes 0 | 18 numbers | match | docs/research/comparison-table.md:18 | S |  |
| TEX | main.tex:242 | Table 2 B3-behaviour scores | ['0.029', '0.042', '0.052', '0.092', '0.100', '0.088'] | [0.029, 0.042, 0.052, 0.092, 0.1, 0.088] | docs/research/comparison-table.md:19 | S |  |
| TEX | main.tex:254 | heading: the caption row ranks above behaviour everywhere | ranks above behaviour everywhere | six final columns yes; SimLingo named [-0.0, 0.146] includes 0; fresh SimLingo seeds (H28) 0.021 [-0.027, 0.062], not_shown | docs/research/comparison-table.md:83; results/h28/read-s27-31.json | W | true of the six columns only; not on SimLingo's named units, nor on fresh seeds |
| TEX | main.tex:256 | caption interval above 0 in all six final columns | all six columns | [True, True, True, True, True, True] | docs/research/comparison-table.md:12 | S |  |
| TEX | main.tex:257 | caption UniAD primary and pooled primary | ['+0.048', '0.010', '0.114', '+0.065', '0.030', '0.095'] | [0.048, 0.01, 0.114, 0.065, 0.03, 0.095] | docs/research/comparison-table.md:12 | S |  |
| TEX | main.tex:259 | query-mean minus caption on UniAD | ['+0.001', '-0.082', '0.082'] | [0.001, -0.082, 0.082] | docs/research/comparison-table.md:30 | S |  |
| TEX | main.tex:260 | caption ties both activation views on UniAD; pooled ranks above every other row | every other row | docs/research/comparison-table.md:28-30 | docs/research/comparison-table.md | S |  |
| TEX | main.tex:261 | caption reads frames through an outside model: a strong describe-what-is-in-view baseline | strong | docs/research/comparison-table.md:119-120 | docs/research/comparison-table.md | S |  |
| TEX | main.tex:267 | B3-infraction above 0 in five of six columns | five of six | 5 | docs/research/comparison-table.md:17 | S |  |
| TEX | main.tex:268 | B3-infraction UniAD primary | ['+0.015', '0.002', '0.042'] | [0.015, 0.002, 0.042] | docs/research/comparison-table.md:17 | S |  |
| TEX | main.tex:273 | query-mean and img-mean UniAD primary | ['+0.049', '-0.006', '0.138', '+0.040', '-0.019', '0.160'] | [0.049, -0.006, 0.138, 0.04, -0.019, 0.16] | docs/research/comparison-table.md:13-14 | S |  |
| TEX | main.tex:278 | m23 and m40 UniAD primary | ['-0.009', '-0.025', '-0.002', '-0.002', '-0.012', '0.003'] | [-0.009, -0.025, -0.002, -0.002, -0.012, 0.003] | docs/research/comparison-table.md:15-16 | S |  |
| TEX | main.tex:277 | m23 slightly below behaviour, m40 ties | slightly below | m23 below True, m40 tie True | docs/research/comparison-table.md:15-16 | S |  |
| TEX | main.tex:280 | B7-pool below behaviour in four of six columns | four of | 4 | docs/research/comparison-table.md:18 | S |  |
| TEX | main.tex:281 | B7-pool pooled primary | ['-0.042', '-0.071', '-0.018'] | [-0.042, -0.071, -0.018] | docs/research/comparison-table.md:18 | S |  |
| TEX | main.tex:285 | finalists rank above behaviour in one final column, pooled all rule | one final column | {'m23': ['pooled all rule'], 'm40': ['pooled all rule']} | docs/research/comparison-table.md:15-16 | S |  |
| TEX | main.tex:286 | m23 and m40 pooled all rule | ['+0.049', '0.017', '0.080', '+0.048', '0.009', '0.083'] | [0.049, 0.017, 0.08, 0.048, 0.009, 0.083] | docs/research/comparison-table.md:15-16 | S |  |
| TEX | main.tex:288 | TF++ all rule m23, m40; SimLingo all rule m23 | ['+0.082', '0.038', '0.116', '+0.064', '0.025', '0.083', '+0.055', '0.002'] | [0.082, 0.038, 0.116, 0.064, 0.025, 0.083, 0.055, 0.002] | docs/research/comparison-table.md:86-87 | S |  |
| TEX | main.tex:294 | interim read 2026-11-22 | 2026-11-22 | docs/JOURNAL.md:4743 | docs/JOURNAL.md | S |  |
| TEX | main.tex:296 | interim: 869 routes, 552 failing | ['869', '552'] | [869, 552] | docs/research/comparison-table.md:64 | S |  |
| TEX | main.tex:297 | interim query-mean lead | ['+0.169', '0.047', '0.206'] | [0.169, 0.047, 0.206] | docs/research/comparison-table.md:56 | S |  |
| TEX | main.tex:299 | interim lead from one cluster of exactly the 14 failing PedestriansOnRoad routes; 0.42 | 14 | docs/research/comparison-table.md:35-36 | docs/research/comparison-table.md | S |  |
| TEX | main.tex:301 | final: 16 such routes among 837 failures; that unit fell to 0.07 | 16 | docs/research/comparison-table.md:35-36 | docs/research/comparison-table.md | S |  |
| TEX | main.tex:302 | lead fell to +0.049 with an interval that includes 0 | +0.049 | [0.049, -0.006, 0.138] | docs/research/comparison-table.md:13 | S |  |
| TEX | main.tex:310 | chance section added after the final read, not pre-registered | not pre-registered | post hoc, not pre-registered | results/h21/chance-floor/chance.json | S |  |
| TEX | main.tex:315 | floor: 10 disjoint random axes of one size; 100,000 draws per size | 10 disjoint | results/h21/chance-floor/report.md:46-47 | results/h21/chance-floor/report.md | S |  |
| TEX | main.tex:319 | UniAD primary floor; counts 837, 16, 11 | ['0.031', '837', '16', '11'] | [0.0306, 837, 16, 11] | results/h21/chance-floor/chance.json | S |  |
| TEX | main.tex:324 | B3-behaviour 0.029; 54% to 59% of draws reach it | ['0.029', '54', '59'] | [0.029, 54.312, 58.559] | results/h21/chance-floor/chance.json multiplicity | S |  |
| TEX | main.tex:326 | B3-infraction 0.044; 12% to 14% | ['0.044', '12', '14'] | [0.044, 12.425, 13.845] | results/h21/chance-floor/chance.json multiplicity | S |  |
| TEX | main.tex:331 | one family of 16: 8 rows on the mean + 4 rows on each of 2 units; bar 0.05/16 = 0.31% | ['16', '0.31'] | [16, 0.3125] | results/h21/chance-floor/chance.json multiplicity | S |  |
| TEX | main.tex:331 | 8 rows on the two-unit mean | eight | 8 | results/h21/chance-floor/chance.json | S |  |
| TEX | main.tex:336 | query-mean 0.078 at 0.30%; caption 0.077 at 0.33% | ['0.078', '0.30', '0.077', '0.33'] | [0.078, 0.304, 0.077, 0.325] | results/h21/chance-floor/chance.json | S |  |
| TEX | main.tex:337 | each share's sampling interval contains the bar | contains the bar | [[0.0027082730185762818, 0.0034010483732940682], [0.0029067126930896817, 0.0036225783116236553]] | results/h21/chance-floor/chance.json | S |  |
| TEX | main.tex:338 | caption on PedestriansOnRoad 0.11 at 0.37%, just above the bar | ['0.11', '0.37'] | [0.11, 0.371] | results/h21/chance-floor/chance.json | S |  |
| TEX | main.tex:342 | two sets of eight: bar 0.63%, all three pass | ['0.63'] | [0.625] | arithmetic; results/h21/chance-floor/chance.json | S |  |
| TEX | main.tex:342 | all three shares under 0.05/8 | all three | [0.00304, 0.00325, 0.00371] | results/h21/chance-floor/chance.json | S |  |
| TEX | fig-chance.tex:345 | Figure 1 (input at main.tex:345): panel A dots and floors | 8 dots, 3 floors | match | results/h21/chance-floor/chance.json table_rows, null2, null2_per_unit | S |  |
| TEX | main.tex:350 | shape-matched tests (B1, per-row label shuffle) still owed; they need the rows' groups | still owed | docs/STATUS.md:486-487 | docs/STATUS.md | S |  |
| TEX | main.tex:355 | label shuffle p = 0.0005 for m23, m40, B3-infraction on both unit sets; 2,000 shuffles | ['0.0005', '0.0005', '0.0005', '0.0005', '0.0005', '0.0005', '2,000'] | [0.0005, 0.0005, 0.0005, 0.0005, 0.0005, 0.0005, 2000] | results/h21/chance-floor/chance.json h21b null1 | S |  |
| TEX | main.tex:361 | caption per unit 0.11 and 0.03 average to at most 0.075, below 0.077 | ['0.11', '0.03', '0.075', '0.077'] | [0.11, 0.03, 0.075, 0.077] | results/h21/chance-floor/chance.json unit_scores | S |  |
| TEX | main.tex:364 | per-unit numbers from the lower-middle run; score the median over runs (view_score.py 107, 128-131) | 107 | docs/research/experiments/f2d-unpooled/view_score.py:107-131 | docs/research/experiments/f2d-unpooled/view_score.py | S |  |
| TEX | main.tex:366 | read in the code and not yet confirmed on the data | not yet confirmed | docs/STATUS.md:471-472 | docs/STATUS.md | S |  |
| TEX | main.tex:370 | caption RightConstruction 0.03, 62% of draws | ['0.03', '62'] | [0.03, 61.961] | results/h21/chance-floor/chance.json | S |  |
| TEX | main.tex:371 | so its lead over the floor comes from PedestriansOnRoad | PedestriansOnRoad | results/h21/chance-floor/report.md:38 | results/h21/chance-floor/report.md | S |  |
| TEX | main.tex:380 | closed-loop-prereg-v1 on 2026-12-04, before any retrained model drove | 2026-12-04 | 2026-12-04 | git tag; docs/STATUS.md:358-359 'Nothing runs yet' | S |  |
| TEX | main.tex:381 | the second lane (TransFuser++) has not been read | has not been read | Lane T scored 2026-12-09: A2 79.8% vs A0 87.4%, H1 p 0.027 at Holm level 0.025 | results/closed-loop/score-T.json; results/closed-loop/holm.json | W | stale since 2026-12-09 |
| TEX | main.tex:386 | no citation for PlanT 2.0 has been checked yet | No citation | cite audit r3 (2026-12-09) checked arXiv 2511.07292; the NeurIPS mock cites gerstenecker2025plant2 | results/h21/cite-audit-neurips-20261209-r3.md:21 | W | stale; the entry is not in docs/paper/refs.bib, which this draft reads |
| TEX | main.tex:389 | discovery pool: 200 routes, seeds 101-103; three largest authorable groups | 200 | docs/prereg-closed-loop.md:62-91 | docs/prereg-closed-loop.md | S |  |
| TEX | main.tex:391 | training scenarios set in towns Fail2Drive does not use | towns that Fail2Drive does not use | docs/prereg-closed-loop.md:108-109 | docs/prereg-closed-loop.md | S |  |
| TEX | main.tex:393 | 34,000 frames per arm; 20% from the targets | 34,000 | docs/prereg-closed-loop.md:35-51 | docs/prereg-closed-loop.md | S |  |
| TEX | main.tex:395 | hazard list written without seeing any failure | without seeing any failure | results/closed-loop/README.md:11 | results/closed-loop/README.md | S |  |
| TEX | main.tex:397 | every batch mixes in an equal share of replay | equal share of replay | docs/prereg-closed-loop.md:37 | docs/prereg-closed-loop.md | S |  |
| TEX | main.tex:402 | 34 targeted routes, 15 fresh traffic seeds | ['34', '15'] | [34, 15.0] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:405 | H2 tested only if H1 passes | only if H1 passes | docs/prereg-closed-loop.md:177 | docs/prereg-closed-loop.md | S |  |
| TEX | main.tex:406 | one-sided paired test, route-cluster bootstrap, 10,000 draws, alpha 0.05 | 10,000 | docs/prereg-closed-loop.md:173-176 | docs/prereg-closed-loop.md | S | S; across lanes Holm applies, and Lane P's Holm level is 0.05 (holm.json) |
| TEX | main.tex:407 | scorer read the lane once, after its freeze | once | docs/prereg-closed-loop.md:167 | docs/prereg-closed-loop.md | S |  |
| TEX | main.tex:423 | Table 3: drives and failure rates A0-A3 | ['510', '88.0', '83.7', '87.1', '87.6'] | [510, 88.0392, 83.7255, 87.0588, 87.6471] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:430 | H1 +1.0 [-4.1, +8.0], p 0.43 | ['+1.0', '-4.1', '+8.0', '0.43'] | [0.9804, -4.1176, 8.0392, 0.4282] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:431 | H2 A3 - A2 +0.6 [-5.1, +4.9] | ['+0.6', '-5.1', '+4.9'] | [0.5882, -5.098, 4.902] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:432 | A0 - A1 +4.3 [-2.2, +12.7], p 0.13 | ['+4.3', '-2.2', '+12.7', '0.13'] | [4.3137, -2.1569, 12.7451, 0.1318] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:433 | A0 - A3 +0.4 [-6.3, +8.4], p 0.50 | ['+0.4', '-6.3', '+8.4', '0.50'] | [0.3922, -6.2745, 8.4314, 0.4968] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:442 | H1 not supported: +1.0, -4.1 to +8.0 | ['+1.0', '-4.1', '+8.0'] | [0.9804, -4.1176, 8.0392] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:443 | no drive lost; every comparison paired all 510 | 510 | lost 0; pairs {510} | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:447 | upper end 8.0 points, about 9% of A0's failures; a fifth is about 18 points | ['8.0', '9', '18'] | [8.0392, 9.1314, 17.6078] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:451 | 581 of 821 A0 infractions are layout collisions | ['581', '821'] | [581, 821] | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:454 | the generic fine-tune came closest; the test cannot separate it from chance | came closest | A0-A1 [4.31, -2.16, 12.75] includes 0 | results/closed-loop/score-P.json | S |  |
| TEX | main.tex:460 | the caption row is the only method that ranks above behaviour on the blind model | only method that ranks above | rows above on UniAD primary: ['caption', 'B3-infraction'] | docs/research/comparison-table.md:12,17 | W | contradicts §3's infraction-log paragraph; Table 1 counts B3-infraction as one of the eight rows |
| TEX | main.tex:462 | no activation method above; views tie with wide intervals; one finalist ties, the other slightly below | No activation method | query-mean, img-mean, m40 tie; m23 below | docs/research/comparison-table.md:13-16 | S |  |
| TEX | main.tex:468 | best row 0.078 on a 0-1 scale; floor 0.031 | ['0.078', '1', '0.031'] | [0.078, 1, 0.0306] | results/h21/chance-floor/chance.json | S |  |
| TEX | main.tex:469 | retraining PlanT on caption groups did not measurably reduce failures | did | Lane P H1 passes False | results/closed-loop/holm.json | S |  |
| TEX | main.tex:476 | a tie leaves room for a lead of up to 0.16 on UniAD | ['0.16'] | [0.16] | docs/research/comparison-table.md:14 | S |  |
| TEX | main.tex:478 | does not show captioning finds unknown failures; types are what is placed in view | unknown failures | findings.md:13 'this favours captions by construction' | research/findings.md | S |  |
| TEX | main.tex:483 | 42 intervals; two exclude 0 by only 0.002 | ['42', '0.002'] | [42, 0.002] | docs/research/comparison-table.md:12-18 | S |  |
| TEX | main.tex:485 | the two edge cells are B3-infraction's lower end and m23's upper end, UniAD primary | B3-infraction, m23 | [(0.002, 'B3-infraction', 'UniAD primary'), (0.002, 'm23', 'UniAD primary')] | docs/research/comparison-table.md | S |  |
| TEX | main.tex:493 | blind test: two units, 27 failing routes, in 837 failures | ['27', '837'] | [27, 837] | docs/research/comparison-table.md:7 | S |  |
| TEX | main.tex:497 | the three new rows are 3 of 219 configurations | 3 of 219 | docs/prereg-views.md:87 | docs/prereg-views.md | S |  |
| TEX | main.tex:498 | the finalists were chosen from those, so their development leads are inflated | leads are inflated | leave-one-seed-out inflation +0.042, -0.058, +0.008: mixed signs, no conclusion | results/h21/selection-inflation/report.md:15-17 | U | stated as fact; the only test reads no conclusion |
| TEX | main.tex:501 | chance check post hoc, bar chosen after the scores | post hoc | chance-floor report.md:3 | results/h21/chance-floor/chance.json | S |  |
| TEX | main.tex:503 | the independent rescore waits for the rows' groups; every cell is one scorer's output | waits | results/h21/rescore-final/report.md:93-96 | results/h21/rescore-final/report.md | S |  |
| TEX | main.tex:505 | the closed-loop result is one lane | one lane | two lanes scored: P 2026-12-06, T 2026-12-09 | results/closed-loop/score-P.json; results/closed-loop/score-T.json | W | Lane T was scored on 2026-12-09 |
| TEX | main.tex:506 | the TransFuser++ lane and the Bench2Drive check (H4) are not yet read | not yet read | Lane T scored; H4 P -1.39 [-3.81, 1.01] non-inferior False; T 1.88 [-1.83, 5.3] non-inferior True | results/closed-loop/checks-P-fixed.json, checks-T-fixed.json | W |  |
| TEX | main.tex:507 | the second training seed is not yet read | second training seed | no seed-2 Fail2Drive score in results/closed-loop/; freeze-P.md:5 'seed 2 descriptive' | results/closed-loop/ | S |  |
| TEX | main.tex:508 | Lane P's rule audit ran after its fine-tunes and passed | passed | docs/STATUS.md:362-363 | docs/STATUS.md | S |  |
| TEX | main.tex:522 | timeline 2026-11-06 (f2d-prereg-v1) | 2026-11-06 | no tag in this clone | docs/paper/prereg.tex | S | docs/paper/prereg.tex:22, :41 print 2026-11-06; the tag is not in this clone (prereg.tex:33) |
| TEX | main.tex:524 | timeline 2026-11-14 (f2d-sprint-a1) | 2026-11-14 | 2026-11-14 | git tag f2d-sprint-a1 | S |  |
| TEX | main.tex:526 | timeline 2026-11-16 (f2d-sprint-a2) | 2026-11-16 | 2026-11-16 | git tag f2d-sprint-a2 | S |  |
| TEX | main.tex:528 | timeline 2026-11-17 (f2d-freeze-1) | 2026-11-17 | 2026-11-16 | git tag f2d-freeze-1 | S | tag 2026-11-16 23:03 PT (07:03 UTC on 11-17); docs/paper/prereg.tex:27 prints 2026-11-17 |
| TEX | main.tex:532 | timeline 2026-11-19 (views-prereg-v1) | 2026-11-19 | 2026-11-19 | git tag views-prereg-v1 | S |  |
| TEX | main.tex:542 | timeline 2026-12-04 (closed-loop-prereg-v1) | 2026-12-04 | 2026-12-04 | git tag closed-loop-prereg-v1 | S |  |
| TEX | main.tex:528 | 2026-11-17: m23 ties on TF++, round 2 opens | ties on TransFuser++ | docs/JOURNAL.md:5175 | docs/JOURNAL.md | S |  |
| TEX | main.tex:530 | 2026-11-18: A4, round 2 closed after 12 tries | 12 tries | docs/JOURNAL.md:5113 | docs/JOURNAL.md | S | commit c3c30467 2026-11-18 18:18 PT; 'twelve tries' docs/JOURNAL.md:5175 |
| TEX | main.tex:534 | 2026-11-22 interim read on 869 routes | 2026-11-22 | docs/JOURNAL.md:4743 | docs/JOURNAL.md | S |  |
| TEX | main.tex:536 | 2026-11-25 final read on 1,198 routes | 2026-11-25 | docs/JOURNAL.md:4705 | docs/JOURNAL.md | S |  |
| TEX | main.tex:538 | 2026-11-29 chance floor; redone 2026-11-30 with one bar for 16 | 2026-11-29 | results/h21/chance-floor/report.md:3-9 | results/h21/chance-floor/report.md | S |  |
| TEX | main.tex:540 | 2026-11-30 caption per-unit gap traced; paper handed back | 2026-11-30 | docs/JOURNAL.md:4517 | docs/JOURNAL.md | S |  |
| TEX | main.tex:544 | 2026-12-06 Lane P scored once: H1 not supported, H2 not tested | 2026-12-06 | docs/JOURNAL.md:4148 | docs/JOURNAL.md | S |  |
| TEX | main.tex:545 | open: independent rescore, B1, per-row label shuffles wait for the rows' groups | Independent rescore | docs/STATUS.md:486-487 | docs/STATUS.md | S |  |
| TEX | main.tex:546 | open: Lane T closed-loop read; H4 on Bench2Drive | Lane T | Lane T scored 2026-12-09 (docs/JOURNAL.md:3806); H4 rescored for both lanes (checks-*-fixed.json) | results/closed-loop/score-T.json | W | both were read |
| POSTER | poster-v3.html:32 | subtitle: activations, behaviour and captions compared with one blind model | one blind model | UniAD is the only blind read | docs/research/comparison-table.md:67 | S |  |
| POSTER | poster-v3.html:50 | diagram: activations = query-mean, img-mean, m23, m40, B7-pool; logs = B3-behaviour, B3-infraction; captions | Model activations | the eight rows of the final table | docs/research/comparison-table.md:12-19 | S |  |
| POSTER | poster-v3.html:63 | grouped without labels; scored by best Jaccard match with known types | Grouped without labels | comparison-table.md:47-48 | docs/research/comparison-table.md | S |  |
| POSTER | poster-v3.html:72 | models SimLingo, TransFuser++, UniAD | SimLingo, TransFuser++, UniAD | comparison-table.md:53 | docs/research/comparison-table.md | S |  |
| POSTER | poster-v3.html:73 | UniAD blind until a pre-registered read | UniAD blind until a pre-registered read | only the test pool; the seed-24 dev screen was seen before the tag | docs/prereg-views.md:74-76 (UniAD's test pool blind until the tag; seed-24 screen a dev pool); docs/JOURNAL.md:4954 | W | the NeurIPS mock, the poster's source, made this fix in r22 |
| POSTER | poster-v3.html:74 | compared with behaviour by pair bootstrap; random-group floor added after the read | pair bootstrap | comparison-table.md:48; chance.json label 'post hoc' | results/h21/chance-floor/chance.json | S |  |
| POSTER | poster-v3.html:83 | headline: only frame captions beat behaviour on every test pool (primary units, the plotted figure) | Only frame captions beat behaviour on every test pool | caption above on all four True; other rows above on all four: [] | docs/research/comparison-table.md:12-18, :55-61 | S |  |
| POSTER | poster-v3.html:746 | blind UniAD and pooled caption leads | ['+0.048', '0.010', '0.114', '+0.065', '0.030', '0.095'] | [0.048, 0.01, 0.114, 0.065, 0.03, 0.095] | docs/research/comparison-table.md:12 | S |  |
| POSTER | poster-v3.html:747 | Fail2Drive's types are visible inserted objects, which favours captions | favours captions | findings.md:13 'this favours captions by construction' | research/findings.md | S |  |
| POSTER | poster-v3.html:747 | five fresh SimLingo seeds do not show the lead again (H28) | ['+0.021', '−0.027', '0.062'] | [0.0208, -0.027, 0.0618] | results/h28/read-s27-31.json | S |  |
| POSTER | poster-v3.html:747 | H28's locked word | do not show the lead again | not_shown | results/h28/read-s27-31.json | S |  |
| POSTER | poster-v3.html:1008 | added after the results: search finalists fell below random groups | Search finalists fell below random groups | UniAD ratio m23 0.65, m40 0.88 | results/h21/chance-floor/chance.json | S |  |
| POSTER | poster-v3.html:1008 | on fresh SimLingo seeds one locked test of m23 read no conclusion | read no conclusion | no_conclusion | results/h27/read.json | S |  |
| POSTER | poster-v3.html:1008 | a second read high, but one failure type carries it | one failure type carries it | H27b high; without PedestriansOnRoad R 1.21 (post hoc) | results/h27b/results.json; results/h21/h27b-check-20261224/report.md:11 | S | post hoc part covered by the card's 'Added after the results' |
| POSTER | poster-v3.html:1016 | retraining on found failures did not measurably help | did not measurably help | H1 passes: P False, T False | results/closed-loop/holm.json | S |  |
| POSTER | poster-v3.html:1304 | PlanT 87.1% vs 88.0%, +1.0 [-4.1, 8.0]; TF++ 79.8% vs 87.4%, +7.7 [0.0, 16.3] | ['87.1', '88.0', '+1.0', '−4.1', '8.0', '79.8', '87.4', '+7.7', '0.0', '16.3'] | [87.0588, 88.0392, 0.9804, -4.1176, 8.0392, 79.7531, 87.4074, 7.6543, 0.0, 16.2963] | results/closed-loop/score-P.json; results/closed-loop/score-T.json | S |  |
| POSTER | poster-v3.html:1304 | TF++ missed the corrected level; its other retrained versions gained as much (descriptive) | missing the corrected level | p 0.027 > 0.025; A1 +6.2, A3 +8.6 vs A2 +7.7 | results/closed-loop/holm.json; results/closed-loop/score-T.json | S |  |
| POSTER | poster-v3.html:1309 | frame captions led behaviour on every test pool, but not clearly on fresh seeds | but not clearly on fresh seeds | test pools as at :83; H28 not_shown | results/h28/read-s27-31.json | S |  |
| POSTER | poster-v3.html:1310 | post hoc: search finalists fell below chance | fell below chance | as at :1008 | results/h21/chance-floor/chance.json | S |  |
| POSTER | poster-v3.html:1311 | retraining: no gain shown from the caption groups | no gain shown | as at :1016 | results/closed-loop/holm.json | S |  |
| POSTER | poster-v3.html:1312 | judge a chosen method on a blind model (lesson) | blind model | m23 fell from 2.40x to 0.65x the floor on the blind model | results/h21/chance-floor/chance.json | S |  |
| POSTER | poster-v3.html:1320 | references: SimLingo CVPR 2025, TF++ ICCV 2023, UniAD CVPR 2023, CARLA CoRL 2017, Predictive Red Teaming CoRL 2025, Fail2Drive IROS 2026, Dr. VLA arXiv 2603.19183 | CVPR 2025 | refs.bib entries agree (Dr. VLA is also CoRL 2026 there) | docs/mock-paper/neurips/refs.bib | S |  |
| POSTER | poster-v3.html:84 | fig-forest: every mark and label | inline svg | regenerated from sources: identical | docs/mock-paper/figures/make_figures.py | S |  |
| POSTER | poster-v3.html:750 | fig-transfer: every mark and label | inline svg | regenerated from sources: identical | docs/mock-paper/figures/make_figures.py | S |  |
| POSTER | poster-v3.html:1017 | fig-closed-loop: every mark and label | inline svg | regenerated from sources: identical | docs/mock-paper/figures/make_figures.py | S |  |
| POSTER | poster-v3.html:84 | fig-forest: the 28 plotted intervals equal the comparison table | 28 cells | True | docs/research/comparison-table.md:12-18, :55-61 | S |  |
| PAGE | page.tsx:19 | description: eight ways compared with behaviour monitoring on a model none was tuned on | Eight ways | eight final-table rows; UniAD blind | docs/research/comparison-table.md | S |  |
| PAGE | page.tsx:105 | headline: the caption method beats behaviour monitoring on the blind model | beats behaviour monitoring on the blind model | [0.048, 0.01, 0.114] | docs/research/comparison-table.md:12 | S |  |
| PAGE | page.tsx:108 | of eight methods, caption ahead on UniAD; apart from it only the infraction log, by a small margin | only the infraction log is | rows above on UniAD primary: ['caption', 'B3-infraction'] | docs/research/comparison-table.md:12-18 | S |  |
| PAGE | page.tsx:109 | activation methods tie behaviour monitoring or trail it | tie with behaviour monitoring or trail it | {'query-mean': 'tie', 'img-mean': 'tie', 'm23': 'below', 'm40': 'tie', 'B7-pool': 'tie'} | docs/research/comparison-table.md:13-18 | S |  |
| PAGE | page.tsx:110 | against random groups no method on UniAD is clearly better than luck | clearly better than luck | as main.tex:72 | results/h21/chance-floor/chance.json | S |  |
| PAGE | page.tsx:110 | on five fresh sets of SimLingo drives the caption lead is not shown again | is not shown again | not_shown, five seeds 27-31 | results/h28/read-s27-31.json | S |  |
| PAGE | page.tsx:111 | retraining PlanT 2.0 did not make it fail measurably less | fail measurably less | H1 p 0.43 | results/closed-loop/holm.json | S |  |
| PAGE | page.tsx:112 | TF++: caption-targeted failed less, missed the corrected level; generic gained about as much | missed the corrected level | A2 +7.7, p 0.027 > 0.025; A1 +6.2 | results/closed-loop/holm.json; results/closed-loop/score-T.json | S |  |
| PAGE | page.tsx:23 | timeline 2026-11-19 wording: before any UniAD outcome was read | before any UniAD outcome was read | before any UniAD test-pool outcome; the seed-24 screen came first | docs/prereg-views.md:74-76 (UniAD's test pool blind until the tag; seed-24 screen a dev pool); docs/JOURNAL.md:4954 | W |  |
| PAGE | page.tsx:23 | timeline 2026-11-19 | 2026-11-19 | git tag views-prereg-v1 | git tag views-prereg-v1 | S |  |
| PAGE | page.tsx:24 | timeline 2026-11-22 | 2026-11-22 | docs/JOURNAL.md:4743 | docs/JOURNAL.md:4743 | S |  |
| PAGE | page.tsx:25 | timeline 2026-11-25 | 2026-11-25 | docs/JOURNAL.md:4705 | docs/JOURNAL.md:4705 | S |  |
| PAGE | page.tsx:26 | timeline 2026-11-28 | 2026-11-28 | docs/JOURNAL.md:4665 'Two independent checks of the final UniAD table' | docs/JOURNAL.md:4665 'Two independent checks of the final UniAD table' | S |  |
| PAGE | page.tsx:27 | timeline 2026-11-29 | 2026-11-29 | results/h21/chance-floor/report.md:3 | results/h21/chance-floor/report.md:3 | S |  |
| PAGE | page.tsx:28 | timeline 2026-11-30 | 2026-11-30 | results/h21/chance-floor/report.md:7-8 (100,000 draws, one family of 16) | results/h21/chance-floor/report.md:7-8 (100,000 draws, one family of 16) | S |  |
| PAGE | page.tsx:29 | timeline 2026-12-01 | 2026-12-01 | docs/JOURNAL.md:4362 | docs/JOURNAL.md:4362; method-search.json (all ten below 0.395, top-10) | S |  |
| PAGE | page.tsx:30 | timeline 2026-12-04 | 2026-12-04 | git tag closed-loop-prereg-v1 | git tag closed-loop-prereg-v1 | S |  |
| PAGE | page.tsx:31 | timeline 2026-12-06 | 2026-12-06 | docs/JOURNAL.md:4148 | docs/JOURNAL.md:4148; holm.json P H1 not passed | S |  |
| PAGE | page.tsx:32 | timeline 2026-12-07 | 2026-12-07 | docs/JOURNAL.md:4070 | docs/JOURNAL.md:4070; transfer.json m23 0.65x, m40 0.88x, behaviour 0.95x | S |  |
| PAGE | page.tsx:33 | timeline 2026-12-08 | 2026-12-08 | docs/JOURNAL.md:3954 | docs/JOURNAL.md:3954; results/h27/read.json no_conclusion | S |  |
| PAGE | page.tsx:34 | timeline 2026-12-09 | 2026-12-09 | docs/JOURNAL.md:3806 | docs/JOURNAL.md:3806; holm.json T p 0.027 > 0.025 | S |  |
| PAGE | page.tsx:35 | timeline 2026-12-14 | 2026-12-14 | results/h21/method-search-synthesis-20261214/report.md | results/h21/method-search-synthesis-20261214/report.md; findings.md 'Jerry stopped it on 2026-12-14' | S |  |
| PAGE | page.tsx:36 | timeline 2026-12-23 | 2026-12-23 | results/h27b/report.md:4 (first written 2026-12-23 23:00 PT) | results/h27b/report.md:4 (first written 2026-12-23 23:00 PT); results.json high | S |  |
| PAGE | page.tsx:31 | timeline 2026-12-06 wording: targeted retraining did not help | targeted retraining did not help | H1 +1.0 [-4.1, 8.0], a tie; the plan's words for a tie: 'did not measurably change failures' | results/closed-loop/score-P.json; docs/prereg-closed-loop.md:189 | W | states a null as an absence; the page's own intro says 'measurably' |
| PAGE | page.tsx:40 | open: the independent rescore waits for each method's groups | independent rescore waits | results/h21/rescore-final/report.md:93-96 | results/h21/rescore-final/report.md | S |  |
| PAGE | page.tsx:41 | open: matching chance tests (each method's own sizes) owed until the groups arrive | owed until | docs/STATUS.md:486-487 | docs/STATUS.md | S |  |
| PAGE | page.tsx:42 | open: a new method counts only on a fresh blind pool | fresh blind pool | policy; findings.md lesson | research/findings.md | S |  |
| PAGE | page.tsx:43 | open: TF++ read once; targeting vs generic needs an interval the plan does not compute | does not compute | research/findings.md:339 | research/findings.md | S |  |
| PAGE | BlindModelClip.tsx:16 | title: activation methods tie behaviour monitoring on the blind model | Activation methods tie behaviour monitoring | {'query-mean': 'tie', 'img-mean': 'tie', 'm23': 'below', 'm40': 'tie', 'B7-pool': 'tie'} | docs/research/comparison-table.md:15 | W | m23's interval lies below 0 (-0.009 [-0.025, -0.002]); the caption under it says the finalist trails |
| PAGE | BlindModelClip.tsx:22 | caption: infraction log also ahead by a small margin; views tie; the finalist trails | The infraction log is also ahead | [0.015, 0.002, 0.042] | docs/research/comparison-table.md:17 | S |  |
| PAGE | ThreeModelsClip.tsx:133 | title: only the caption method stays ahead on every model | stays ahead on every model | test pools yes; fresh SimLingo seeds not_shown (+0.021 [-0.027, 0.062]); SimLingo named units +0.069 [-0.000, 0.146] | docs/research/comparison-table.md:55, :83; results/h28/read-s27-31.json | W | the poster's same headline was narrowed to 'every test pool' in 62acaeec |
| PAGE | ThreeModelsClip.tsx:143 | caption: primary units; SimLingo and TF++ read during development; UniAD blind | read | comparison-table.md:67 | docs/research/comparison-table.md | S |  |
| PAGE | AgainstLuckClip.tsx:75 | title: no method clearly beats random groups on UniAD | No method clearly beats random groups | as main.tex:72 | results/h21/chance-floor/chance.json | S |  |
| PAGE | AgainstLuckClip.tsx:81 | bar 3.125 in 1,000 (0.31%) | ['3.125', '0.31'] | [3.125, 0.3125] | results/h21/chance-floor/chance.json | S |  |
| PAGE | AgainstLuckClip.tsx:87 | post hoc; strips from 100,000 draws; three scores at the bar; caption on pedestrians 3.71 in 1,000; none clearly past it | Three scores sit at the bar | draws 100000; caption Ped 0.00371 | results/h21/chance-floor/chance.json | S |  |
| PAGE | AgainstLuckClip.tsx:90 | behaviour monitoring scores no better than chance | no better than chance | 0.58559 | results/h21/chance-floor/chance.json | S |  |
| PAGE | final-read.json:1 | final table rendered by ResultsExplorer and the clips: 42 cells and 6 scores | 42 + 6 | True | docs/research/comparison-table.md:12-19 | S |  |
| PAGE | final-read.json:1 | development-model cells (SimLingo, TF++) | 6 cells | True | docs/research/comparison-table.md:55-61 | S |  |
| PAGE | final-read.json:1 | chance strips: scores and conservative shares | 5 rows + pedestrians | True | results/h21/chance-floor/chance.json multiplicity | S |  |
| PAGE | ResultsExplorer.tsx:9 | UniAD blind, no method tuned on it; pooled: two of three used in development | blind, no method tuned on it | comparison-table.md:67 | docs/research/comparison-table.md | S |  |
| PAGE | page.tsx:123 | final table aside: UniAD job 41710304 | UniAD job 41710304 | comparison-table.md:5 | docs/research/comparison-table.md | S |  |
| PAGE | Transfer.tsx:41 | slopegraph: 16 ratios (score over best-size floor), labels to 0.1x | 16 ratios | True | results/h21/chance-floor/chance.json (simlingo, uniad null2 best_size_mean; table scores) | S |  |
| PAGE | Transfer.tsx:96 | captions and window means kept 93-116% of their SimLingo level | ['93', '116'] | [92.8677, 116.2623] | results/h21/chance-floor/chance.json | S |  |
| PAGE | Transfer.tsx:100 | finalists kept 27-36%, below random groups; behaviour kept 45% | ['27', '36', '45'] | [27.1857, 35.7259, 45.1121] | results/h21/chance-floor/chance.json | S |  |
| PAGE | Transfer.tsx:104 | behaviour 0.9x the random floor on UniAD | ['0.9'] | [0.9463] | results/h21/chance-floor/chance.json | S |  |
| PAGE | Transfer.tsx:108 | H27: 393 fresh drives; m23 1.3x, infraction log 1.9x; locked read no conclusion; three seeds 2.8x | ['393', '1.3', '1.9', '2.8'] | [393, 1.2706, 1.8861, 2.78] | results/h27/read.json; results/h27/report.md:76 | S |  |
| PAGE | Transfer.tsx:108 | H27 data copy in transfer.json | 393, 1.271, 1.886 | [393, 1.271] | results/h27/read.json | S |  |
| PAGE | Transfer.tsx:108 | the reading moves between fell and held with window and number of groups | moves between fell and held | research/findings.md:85-88 | research/findings.md | S | post hoc check; the section's 'Post hoc' label covers it |
| PAGE | Transfer.tsx:112 | H27b: 374 drives; m23 2.2x [1.1x, 2.3x], high; 6 PedestriansOnRoad failures; without them 1.2x; lead +0.048 [-0.022, 0.110] | ['374', '2.2', '1.1', '2.3', '6', '1.2', '0.048', '-0.022', '0.110'] | [374, 2.1802, 1.1405, 2.3017, 6, 1.21, 0.0477, -0.0225, 0.1105] | results/h27b/results.json; results/h21/h27b-check-20261224/report.md:11 | S |  |
| PAGE | Transfer.tsx:112 | H27b limits: rule locked before the drives; check added afterwards; says nothing about other models or search inflation | says nothing about other models | results/h27b/report.md:3, :13, :41 | results/h27b/report.md | S |  |
| PAGE | Transfer.tsx:116 | H28: 963 drives, five seeds; +0.021 [-0.027, 0.062]; round 2 +0.023 [-0.014, 0.067] | ['963', '0.021', '-0.027', '0.062', '0.023', '-0.014', '0.067'] | [963, 0.0208, -0.027, 0.0618, 0.0229, -0.0143, 0.0674] | results/h28/read-s27-31.json; results/h28/round2/read-s27-31.json | S |  |
| PAGE | Transfer.tsx:116 | H28 data copy in transfer.json | 963, 0.021, 0.023 | [963] | results/h28/read-s27-31.json | S |  |
| PAGE | Transfer.tsx:116 | plan locked before any frame was described; second round added afterwards | locked before any frame was described | results/h28/check.md:15 | results/h28/check.md | S |  |
| PAGE | Transfer.tsx:120 | on TF++ query-mean ranked below behaviour | query-mean ranked below behaviour | [-0.019, -0.052, -0.004] | docs/research/comparison-table.md:56 | S |  |
| PAGE | Transfer.tsx:128 | Transfer section is post hoc | Added after the results | post hoc, not pre-registered | results/h21/chance-floor/chance.json | S |  |
| PAGE | closed-loop.json:1 | closed-loop data: arms, comparisons, infractions, Holm levels | both lanes | True | results/closed-loop/score-P.json; results/closed-loop/score-T.json; holm.json | S |  |
| PAGE | ClosedLoop.tsx:91 | PlanT 87.1% vs 88.0%, +1.0, p 0.43; TF++ 79.8% vs 87.4%, +7.7 [0.0, 16.3], p 0.027; level 0.025 | ['87.1', '88.0', '1.0', '0.43', '79.8', '87.4', '7.7', '0.0', '16.3', '0.027', '0.025'] | [87.0588, 88.0392, 0.9804, 0.4282, 79.7531, 87.4074, 7.6543, 0.0, 16.2963, 0.027, 0.025] | results/closed-loop/score-P.json; results/closed-loop/score-T.json; holm.json | S |  |
| PAGE | ClosedLoop.tsx:95 | TF++ generic 81.2% and hazard 78.8%, about as much below the released model (descriptive) | ['81.2', '78.8'] | [81.2346, 78.7654] | results/closed-loop/score-T.json | S |  |
| PAGE | ClosedLoop.tsx:99 | PlanT: 581 of 821 infractions are layout collisions | ['581', '821'] | [581, 821] | results/closed-loop/score-P.json | S |  |
| PAGE | ClosedLoop.tsx:99 | PlanT sees an object list, road map and route; its list holds static objects from construction scenarios only | construction scenarios only | docs/mock-paper/neurips/main.tex:1016 | docs/mock-paper/neurips/main.tex | S | premise from cite audit r37 P9 (arXiv 2511.07292 App. B); the reason itself is marked not checked |
| PAGE | ClosedLoop.tsx:103 | scored 2026-12-06 and 2026-12-09; TF++ H3 +2.8 [-4.2, +9.7]; H4 +1.9 [-1.8, +5.3] within the margin | ['2.8', '−4.2', '+9.7', '+1.9', '−1.8', '+5.3'] | [2.7778, -4.1667, 9.7222, 1.8825, -1.8275, 5.3046] | results/closed-loop/checks-T-fixed.json | S |  |
| PAGE | ClosedLoop.tsx:103 | H4 within the planned margin (one-sided lower bound >= -2) | within the planned margin | -1.18 | results/closed-loop/checks-T-fixed.json | S |  |
| PAGE | ClosedLoop.tsx:111 | intro: two planners, three fine-tunes each at one frame budget; routes held out of training, not discovery; plan fixed first | Two planners | docs/prereg-closed-loop.md §2, §6; tag 2026-12-04 | docs/prereg-closed-loop.md | S |  |
| PAGE | ClosedLoop.tsx:122 | filled dot = interval above 0; only the caption-targeted row is a test | Only the caption-targeted row is a test | score-*.json roles: H1 primary, others descriptive | results/closed-loop/score-P.json | S |  |
| PAGE | page.tsx:131 | section aside: both lanes pre-registered | pre-registered | closed-loop-prereg-v1 | docs/prereg-closed-loop.md | S |  |
| PAGE | method-search.json:1 | ten rows' top-10 scores, overall and per gap | 10 rows | True | VARIANTS.md:1538-1547 | S |  |
| PAGE | MethodSearch.tsx:92 | intro: ten new methods on the dev pool (593 routes, 174 failing), each written before scoring; none beat the finalist | Each recipe was written down before it was scored | pool 593/174; max 0.327 < 0.395 | VARIANTS.md:1533 | S | scores are top-10, which the page does not name |
| PAGE | MethodSearch.tsx:72 | ten score between 0.149 and 0.327 overall, all below the finalist's 0.395 | ['0.149', '0.327', '0.395'] | [0.149, 0.327, 0.395] | VARIANTS.md:1533 | S |  |
| PAGE | MethodSearch.tsx:72 | so a better clustering recipe is not what the activation methods were missing on the blind model | not what the activation methods | none of the ten was scored on UniAD; the dev pool says nothing about the blind model | VARIANTS.md:1528-1550 | U | an extrapolation from the dev pool to the blind model |
| PAGE | MethodSearch.tsx:76 | none above 0.167 on pedestrians; finalist 0.444; six of 52 later tries reach 0.444 | ['0.167', '0.444', '52'] | [0.167, 0.444, 52] | research/findings.md:297-306 (52 tries; 46 below m23's top-10 0.444 there) | S |  |
| PAGE | MethodSearch.tsx:76 | the six rely on the finalist's 4-route group: five exactly, one inside a 5-route group | five hold it exactly | research/findings.md:305-306 | research/findings.md | S |  |
| PAGE | MethodSearch.tsx:80 | j38 custom obstacles 0.387; infraction log 0.394; finalist 0.210 | ['0.387', '0.394', '0.210'] | [0.387, 0.394, 0.21] | VARIANTS.md:1546 | S |  |
| PAGE | MethodSearch.tsx:84 | pool read by 242 methods after this batch and 325 when stopped on 2026-12-14 | ['325'] | [325] | results/h21/method-search-synthesis-20261214/report.md | S |  |
| PAGE | MethodSearch.tsx:84 | 242 methods after this batch | 242 | 242 | VARIANTS.md:1547 (232 + 10) | S |  |
| PAGE | MethodSearch.tsx:84 | a claim needs a method frozen in advance and scored on routes no method was tuned on, and none exist yet | and none exist yet | m23, frozen 2026-11-16, was scored on fresh seeds (H27 2026-12-08, H27b 2026-12-23); captions on H28 | results/h27/read.json; results/h27b/results.json; results/h28/read-s27-31.json | W | stale since 2026-12-08 |
| PAGE | page.tsx:135 | section aside: development pool, 2026-12-01 | search.date | 2026-12-01 | dashboard/src/data/method-search.json | S |  |

TEX: 140 claims, S 127, W 11, U 2
POSTER: 26 claims, S 25, W 1, U 0
PAGE: 76 claims, S 70, W 5, U 1
total: 242 claims, S 222, W 17, U 3
