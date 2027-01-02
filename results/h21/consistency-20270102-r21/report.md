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
| A: poster, research page | 313 | 306 | 6 | 0 | 1 | 0 |
| B: side draft | 201 | 191 | 8 | 2 | 0 | 0 |
| C: findings, "Current understanding" | 293 | 286 | 5 | 1 | 1 | 0 |
| D: rest of findings, state file, comparison table | 374 | 303 | 8 | 0 | 0 | 63 |
| E: status page, lines 1 to 160 | 173 | 166 | 1 | 5 | 0 | 1 |
| F: notes on D62 to D81, r72, r73, H29's rehearsal check | 45 | 41 | 3 | 1 | 0 | 0 |
| **All** | **1,399** | **1,293** | **31** | **9** | **2** | **64** |

The 31, 9 and 2 rows stand on 37 lines, because reader F met four lines that C or D had met and one line holds two claims. 33 lines are changed, and four stand in the comparison table (below).
Four rows are counted as the critic corrected them (below).
Neither of the two wrong claims is a wrong measurement. No score, no interval and no locked word changes, and `docs/mock-paper/neurips/main.tex` is not touched.

## What changed

Line numbers are those at 9d78d1af. "Paper" is `docs/mock-paper/neurips/main.tex`.

| Place | Before | After | Source |
|---|---|---|---|
| Poster, headline of the large chart | "Only frame captions beat behaviour on every test pool" | "... rank above behaviour ..." | Paper 93-95, 742 |
| Poster, caption of that chart | shuffled types give a TF++ lead in 160 of 200 tries, but rarely one this large | with no signal the rule puts captions ahead in 96 (TF++) and 20 (SimLingo, all five seeds) of 200 tries on the fresh drives, 5 would be fair | Paper 697, 700, 706 |
| Poster, text beside the lower chart | behaviour no better than random groups on UniAD | adds that SimLingo's is the one test pool where it is shown to beat them, and that a stricter shuffle reaches the TF++ lead in 4 of 10,000 tries | Paper 723, 844 |
| Poster, first closing point | behaviour beats random groups only on SimLingo's pool | "by a rule that names false winners on fresh drives (post hoc)" | Paper 94, 1200 |
| Research page, opening | no word on a rule that fires without a signal | 96 of 200 tries on fresh TF++ drives and 17 to 32 on three overlapping sets of SimLingo's, about 5 for a fair rule; "not checked on the test pools, so no lead here is a win yet" | Paper 93-94, 708 |
| Research page, title of the clip on three models | "Only the caption method is ahead on every model's test pool" | "... ranks above behaviour on ..." | Paper 746 |
| Research page, its description | "Eight ways ... compared with behaviour monitoring" | "Seven ways ..." (behaviour is the eighth) | Paper 538 |
| Research page, entry of 2026-12-23 | "much of that is one failure type", as part of the locked read | "A check added afterwards finds ..." | Paper 999 |
| Research page, method search | 0.395 without its metric | "top-10 best match, a secondary score" | `results/h21/20261201-004543-22863/report.md:44` |
| Research page, method search | routes that no method was tuned on: "none exist yet" (wrong: UniAD's were) | "a fresh blind pool, and there is none yet" | Paper 95 |
| Side draft: abstract, rule, Table 2's caption, results, what the study shows, limits (8 places) | the lead without the rule's false winners, the unlike lists, the unconfirmed pooling rule, TF++'s two route sets and the 10 route pairs; "strong baseline" | each limit added in one or two sentences; "strong" cut | Paper 93-94, 508-511, 626, 706-708, 817-818, 1200, 1280, 1408-1415, 3199-3200 |
| Side draft: date, rescore | dated 2026-12-24; "every cell is one scorer's output" | dated 2027-01-02; one row, the units and the coverage are matched | Paper 3398-3401 |
| Findings 10, 12 | "Captions beat behaviour on all three test pools" | they pass the rule, "but no win is shown"; two types, 27 failing routes, pooling rule not confirmed | Paper 94, 221-222, 511 |
| Findings 32 | "Two planned secondaries include 0" (wrong: three do, and the third stood in the sentence before) | "Two more ..." | `results/h29/report.md:56` |
| Findings 40, 65, 333, 505, 528 | D62's second lead, the conditions of the price, the date of D80's count and "did not help" | added or corrected | Paper 1256, 1285, 1189-1190, 2893; D78's report, line 9 |
| State file, F1 and D76 to D79 | "supported"; prices without conditions | "supported by the plan's rule; no win is shown"; conditions added | Paper 221-223, 1256 |
| Status 9, 24, 31, 37, 118, 150 | two prices without conditions, a request that a newer one replaces, one count in place of two, two sentences out of date, the old number of a finding | corrected | Paper 1256; `docs/JOURNAL.md`, entry of 2027-01-01 |

Nine more changes are not among the 33 lines. Three places on the poster (the caption of the large chart, the text beside the lower chart and the first closing point) were right but left out the rule or a limit. The status page's line 121 got the new number of a finding, the state file names this round, and the poster's README has a new date. The open question on a fourth model now says that it was dropped on 2026-12-07. "Finding 1" in `findings.md` now reads
"item 1", because the paper's Finding 1 is another one today. The status page's note on spent credit got its date, since nothing else records that amount.

## Left for Jerry and Chris: four lines of the comparison table

`docs/research/comparison-table.md` holds Chris's final read and is a shared file, so it is not edited. Proposed words:

1. Lines 27-28, "ranks above the fleet's behaviour signal on the blind model ... and pooled": add "By the plan's rule only. No win is shown: post hoc, the rule names false winners on
   the driving pools where it was checked, which are not these test pools, and the pooling rule is not yet confirmed."
2. Lines 28-29, "Pooled primary, it ranks above every other row, incl. `query-mean` ... and m23": only the intervals against behaviour and `query-mean` are recorded (Paper 1470-1472).
   Say "scores higher than every other row; only its intervals against B3-behaviour and `query-mean` are recorded".
3. Line 34, "It does rank above m23 (+0.058 [0.008, 0.173])": this is the view chosen again in every draw, and the plan makes no ranking claim from it (Paper 1474). Say "Its lead over m23 is ..., which ranks no row".
4. Lines 48-49, what bold means: add "This rule can name false winners (mock paper, Section 4.1)."

63 of the 64 claims without a source are also in this table: interim cells, captions' score on one UniAD unit, and cells of other unit sets whose score files are not public. D80 counts such numbers.

## Differences that stay

- m23's ratio on seeds 30 and 31 without one type is 1.20 in the paper and 1.21 in the state file. Both are right: they use two streams of random groups (`results/h27b/report.md:14-16`).
- Against the tree cut once D78's report finds a true lead of 0.05 in 26% to 80% of tries, and `findings.md` says 25% to 80%, which spans both programs.

## Checks

- Poster: one page, and no text leaves its box (looked at in a picture of 2,160 by 1,440 points). A first version ran one line over and was shortened. PDF and preview are made again.
- Side draft: 0 undefined references, 0 overfull lines, 10 pages (it had 9).
- Dashboard: its 54 tests pass. The type check reports two errors in files that this round did not touch; they need types that a full build makes. The page was not built, looked at or deployed.

## The critic

A first critic (a language model of another size, same family) read every changed sentence, its surroundings and 40 rows marked "agrees", drawn with a fixed random seed. It found twelve problems, and all twelve
were repaired. The worst were mistakes that this round itself had made:

- The price of 560 to 800 pairs had got the condition "both lists name 60% of the types" in three files. It holds if the *tree* names 60% and both rows have the same mean score, and the two conditions exclude each other (D78's report, line 31).
- The side draft said "Neither lead is a win". The paper says that no win is *shown*. It also said "wherever we checked it", but on handwritten digits this was not shown (Paper 3175).
- The side draft said that one row of Table 2 was matched by an independent scorer. That row is SimLingo's, and Table 2 does not print it.
- The poster's new caption did not say which TF++ drives the 96 belongs to, and it had lost the one fact that supports the TF++ lead.

Of the 40 rows 36 were right, two were wrong and two had weak support. So about one "agrees" in twenty may be too kind. Three of these four rows are corrected in `claims.tsv`, with one more that the critic met outside its sample.

A second, fresh critic read the repairs, this report and the new journal and status entries. It recounted `claims.tsv` and found the same totals. It found eight problems, all repaired. Most were in the two entries, which
claimed that the poster says "no win is shown" (it says that the rule names false winners). Two were on the poster: "Here" could be read as the wrong pool, and a count of three pools stood beside the lead of one.
The small repairs after it were read by the writer only.

## Not verified

- The six readers were language models of one family. Each read its own text whole, but searched the paper instead of reading it from start to end. Most rows marked "agrees" rest on
  a match found by search, and nobody read them a second time. Every row with another verdict was opened at its source by the writer, except the 62 of the comparison table that the reader had marked "no source".
- For lines 343 to 496 of `findings.md` the reader checked by program that the numbers stand in the cited reports, and did not compare the sentences one by one.
- `README.md`, `docs/paper/`, `docs/steps/progress.yaml`, `docs/prereg-*.md`, old journal entries and old reports were not compared.
