## 2026-12-28 — Review round 69: the mock paper now says that its first finding rests on a rule nobody has tested where it matters

A round of hostile review read the mock NeurIPS paper from start to end ([report](review-20261228-r69.md)). It looked hardest at the checks added since the last round. Nothing new was computed. No locked
word changes, and every number comes from a committed file.

The study compares ways of grouping a driving model's failures. Its reading rule says that one way beats another when a 95% interval of the difference lies above 0. A **false alarm** is when the rule says so and
nothing is there. Earlier today we learned that the rule gives far too many: on H29, the locked test on new TransFuser++ drives, it fires in 96 of 200 tries with no signal at all. A fair interval would give about 5.

- **What was wrong in the paper.** The abstract told the reader that H29's word `replicates` says little. It did not say that the main result, captions over behaviour on the three test pools, was read with the same rule. Nobody has measured
  the false alarms on those pools, because the group files are in Chris's account. The abstract, the introduction, the rule itself, Figure 1, the discussion, the limits and the checklist now say it. "Finding 1 shows that" became "Finding 1
  says that, by the plan's rule".
- **The other results use the rule too.** The paper now says so. There is one comforting fact, on the five SimLingo pools where the check could be run. All four leads over behaviour whose interval is above 0 are also larger than nearly all leads with made-up failure types. The infraction log's leads lean far
  less than the captions' do, but those of m23, the method that the search chose, can lean as much.
- **One number was in the wrong place.** To test a lead, the failing routes are shuffled among the failure types, as one deals cards, and both lists are scored again. There are two ways to shuffle, and the first failed its own check. The paper set behaviour's score
  of 0.072 beside 0.069, the average of the first way, in a sentence about the second. The right number is 0.078, so behaviour scores a little below its own average with made-up types.
- **What "4 in 10,000" means.** Random types reach H29's caption lead that rarely. But the captions alone have the same small chance as their lead does. So the number shows that captions follow the failure types. It does not show that they beat a rival that follows them too.
- **Plain words.** The paper never explained its made-up types. It does now, and it also says that the stricter way was chosen late and has had little testing of its own.
- **The paper is too crowded.** It has 35 pages and reports 62 checks made after the results were known. Section 4.2 lost about 100 words that the appendix already had, while the abstract grew by about 30. The report lists about five more pages that could go, with line numbers. That is Jerry's decision, so
  they are still there.

Left open: running the shuffle check, the false-alarm count and the count of wasted list places on the three test pools, which needs Chris's files and a plan committed first. If captions' lead on SimLingo's test pool does not stand out there, the
claim about "all three models" has to go. A second reader checked every changed sentence and put back four limits that the shortening had dropped or blurred (last section of the report). The paper builds with no errors, its body ends on page 9, and the references start on page 10.
