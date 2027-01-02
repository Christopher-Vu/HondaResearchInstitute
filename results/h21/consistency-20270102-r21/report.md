# Consistency round 21: the texts outside the mock paper

2027-01-02. Plan: `plan.md`, committed alone (d11b4873) before any claim was judged. All claims with their sources: `claims.tsv`. Stored
files only, so this is no new look at any drives. 0 SU (cluster units), no paid calls.

## Answer

**The texts outside the mock paper had the right numbers but left out its first finding.** Since the last comparison (round 19,
2026-12-28) the paper says first that its own ranking rule names false winners. The poster, the side draft and the opening of the
research page did not say so, and `research/findings.md` still opened with "Captions beat behaviour on all three test pools". All four
now carry the limit.

| | Claims | Agree | Say more than the paper | Stale | Wrong | No source found |
|---|---|---|---|---|---|---|
| A: poster, research page | 313 | 308 | 4 | 0 | 1 | 0 |
| B: side draft | 201 | 191 | 8 | 2 | 0 | 0 |
| C: findings, "Current understanding" | 293 | 287 | 4 | 1 | 1 | 0 |
| D: rest of findings, state file, comparison table | 374 | 304 | 8 | 0 | 0 | 62 |
| E: status page, lines 1 to 160 | 173 | 166 | 1 | 5 | 0 | 1 |
| F: notes on D62 to D81, r72, r73, H29's rehearsal check | 45 | 41 | 3 | 1 | 0 | 0 |
| **All** | **1,399** | **1,297** | **28** | **9** | **2** | **63** |

The 28, 9 and 2 rows name 36 places, because readers C and F met three places twice. 32 are changed, and four stand in the comparison table (below).
Neither of the two wrong claims is a wrong measurement. No score, no interval and no locked word changes, and `docs/mock-paper/neurips/main.tex` is not touched.

## What changed

Line numbers are those at 9d78d1af. "Paper" is `docs/mock-paper/neurips/main.tex`.

| Place | Before | After | Source |
|---|---|---|---|
| Poster, headline of the large chart | "Only frame captions beat behaviour on every test pool" | "... rank above behaviour ..." | Paper 93-95, 742 |
| Poster, caption of that chart | shuffled types give a TF++ lead in 160 of 200 tries | with no signal the rule names captions in 96 of 200 tries on TF++ | Paper 93, 708 |
| Poster, first closing point | behaviour beats random groups only on SimLingo's pool | the rule also names false winners. The fact about random groups stands on the poster for UniAD | Paper 1200 |
| Research page, opening | no word on a rule that fires without a signal | 96 of 200 tries on fresh TF++ drives and 17 to 32 on SimLingo's, about 5 for a fair rule, "so no lead here is a win yet" | Paper 93-94, 708 |
| Research page, entry of 2026-12-23 | "much of that is one failure type", as part of the locked read | "A check added afterwards finds ..." | Paper 999 |
| Research page, method search | 0.395 without its metric | "top-10 best match, a secondary score" | `results/h21/20261201-004543-22863/report.md:44` |
| Research page, method search | routes that no method was tuned on: "none exist yet" (wrong: UniAD's were) | "a fresh blind pool, and there is none yet" | Paper 95 |
| Side draft: abstract, rule, Table 2's caption, results, what the study shows, limits (8 places) | the lead without the rule's false winners, the unlike lists, the unconfirmed pooling rule, TF++'s two route sets and the 10 route pairs; "strong baseline" | each limit added in one or two sentences; "strong" cut | Paper 93-94, 508-511, 626, 706-708, 817-818, 1200, 1280, 1408-1415, 3199-3200 |
| Side draft: date, rescore | dated 2026-12-24; "every cell is one scorer's output" | dated 2027-01-02; one row, the units and the coverage are matched | Paper 3398-3401 |
| Findings 10, 12 | "Captions beat behaviour on all three test pools" | they pass the rule, "but no win is shown"; two types, 27 failing routes, pooling rule not confirmed | Paper 94, 221-222, 511 |
| Findings 32 | "Two planned secondaries include 0" (wrong: three do, and the third stood in the sentence before) | "Two more ..." | `results/h29/report.md:56` |
| Findings 40, 65, 333, 505, 528 | D62's second lead, the conditions of the price, the date of D80's count and "did not help" | added or corrected | Paper 1256, 1285, 1189-1190, 2893; D78's report, line 11 |
| State file, F1 and D76 to D79 | "supported"; prices without conditions | "supported by the plan's rule; no win is shown"; conditions added | Paper 221-223, 1256 |
| Status 9, 24, 31, 37, 118, 150 | two prices without conditions, a request that a newer one replaces, one count in place of two, two sentences out of date, the old number of a finding | corrected | Paper 1256; `docs/JOURNAL.md`, entry of 2027-01-01 |

Three more changes are not among the 36. The open question on a fourth model now says that it was dropped on 2026-12-07. "Finding 1" in `findings.md` now reads
"item 1", because the paper's Finding 1 is another one today. The status page's note on spent credit got its date, since nothing else records that amount.

## Left for Jerry and Chris: four lines of the comparison table

`docs/research/comparison-table.md` holds Chris's final read and is a shared file, so it is not edited. Proposed words:

1. Lines 27-28, "ranks above the fleet's behaviour signal on the blind model ... and pooled": add "By the plan's rule only. No win is shown: the rule names false winners on
   the pools where it was checked, and the pooling rule is not yet confirmed."
2. Lines 28-29, "Pooled primary, it ranks above every other row, incl. `query-mean` ... and m23": only the intervals against behaviour and `query-mean` are recorded (Paper 1470-1472).
   Say "scores higher than every other row; only its intervals against B3-behaviour and `query-mean` are recorded".
3. Line 34, "It does rank above m23 (+0.058 [0.008, 0.173])": this is the view chosen again in every draw, and the plan makes no ranking claim from it (Paper 1474). Say "Its lead over m23 is ..., which ranks no row".
4. Lines 48-49, what bold means: add "This rule can name false winners (mock paper, Section 4.1)."

The 62 claims without a source are also in this table: interim cells and cells of other unit sets whose score files are not public. D80 counts such numbers.

## Differences that stay

- m23's ratio on seeds 30 and 31 without one type is 1.20 in the paper and 1.21 in the state file. Both are right: they use two streams of random groups (`results/h27b/report.md:14-16`).
- The price of D78 is 26% to 80% in its report and 25% to 80% in `findings.md`, which spans both programs.

## Checks

- Poster: one page, and no text leaves its box (looked at in a picture of 2,160 by 1,440 points). A first version ran one line over and was shortened. PDF and preview are made again.
- Side draft: 0 undefined references, 0 overfull lines, 10 pages (it had 9).
- Dashboard: its 54 tests pass. The type check reports two errors in files that this round did not touch; they need types that a full build makes. The page was not built, looked at or deployed.

## Not verified

- The six readers were language models of one family. Each read its own text whole, but searched the paper instead of reading it from start to end. Most rows marked "agrees" rest on
  a match found by search, and nobody read them a second time. Every row with another verdict was opened at its source by the writer, except the 62 of the comparison table.
- For lines 343 to 496 of `findings.md` the reader checked by program that the numbers stand in the cited reports, and did not compare the sentences one by one.
- `README.md`, `docs/paper/`, `docs/steps/progress.yaml`, `docs/prereg-*.md`, old journal entries and old reports were not compared.
