# Findings (paper backbone)

Goal set 2026-12-07 by Jerry: findings presentable at a NeurIPS-level venue. Sources of record are
`docs/research/comparison-table.md`, `results/h21/chance-floor/`, `results/closed-loop/score-P.json`, `score-T.json`, `holm.json`
and the files tagged inline. This file only says what they mean together; every number below is copied from one of them.
The comparison table is a Markdown text. For 60 main numbers of the mock paper no better public source than this table was found, and the score files that public scripts name for at least 45 of them are not committed (D80, item 9). Since 2026-12-31 the mock paper marks these numbers with a sign (†, Appendix G.1); the files are still missing.

## Current understanding

1. **Captions pass the rule against behaviour on all three test pools (pre-registered, blind on UniAD), but no win is shown: post hoc, the rule names false winners on all four driving pools where it was checked (three overlap), and on the test pools that rate is not measured. On fresh TF++ drives their lead is one that rarely comes when the failures are dealt at random among the failure types (share 0.0005, post hoc). On fresh SimLingo seeds no lead is shown. Behaviour is a weak rival on UniAD and on the fresh TF++ drives (post hoc).** Grouping a language model's
   descriptions of the frames before each failure is the only row whose interval clears B3-behaviour on the SimLingo,
   TF++ and UniAD test pools and pooled (UniAD +0.048 [0.010, 0.114], from two types, 27 failing routes and at most 10 route pairs, mostly from one small unit; pooled +0.065 [0.030, 0.095],
   two of its three models read before scoring and its pooling rule not yet confirmed). It reads what is in view,
   and Fail2Drive's types are inserted visible objects, so this favours captions by construction.
   Two of the four caption leads shown so far are over a weak rival (post hoc, review r70, concern 477). Behaviour is at chance on UniAD (0.95 times the random floor) and shows no clear link to the failure types on H29's drives. It works on SimLingo
   (2.10 times the floor on the test pool; 0.147 against 0.096 on dealt types on H28's pool), where a caption lead is shown on the test pool and not on the five fresh seeds. TF++'s test pool has no floor. So of these five pools
   only SimLingo's test pool shows a lead over a rival known to work. No cause was tested.
   An image model without language was tried on SimLingo's test pool only, before the comparison plan (planned, `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`): three groupings of DINOv2's image tokens score 0.105, 0.107 and 0.084
   against behaviour's 0.131, and the best of the three is not shown to beat it (-0.024 [-0.037, 0.068]). DINOv2's plain average was not scored, so this does not show that language is what helps.
   On six fresh TF++ seeds (113 to 118, H29, locked before any drive; 1,194 routes, 340 failing, 5 units, 16 failing pairs) the lead is
   +0.093 [0.035, 0.146], `replicates` (measured, `results/h29/report.md`), beside the test pool's +0.103 [0.033, 0.143]. It stays above 0
   with each unit left out and with a second set of descriptions, and a second program gives the same word.
   The word itself says little, and the size of the lead carries the result (post hoc, measured, `results/h29/rehearsal-check/report.md`; the rule for reading
   this run was public before it ran). On H29's own drives the same rule gives `replicates` in 96 of 200 tries with no signal in either row, and in 160 of 200 with both
   real lists and the failing pairs dealt into random units. That deal was later found too generous on the SimLingo pools (D63, below). The matched deal, preferred only after that was seen, also keeps each unit's number of
   failing drives. It was run once with 10,000 tries under a rule made public before (`results/h29/rehearsal-check/h29-matched-deal.txt`): 4 of them reach +0.093 (share 0.0005) and their mean is
   +0.039. Then every distinct matched deal was scored once, with code audit r56's command and its reading rule public before (`results/h29/rehearsal-check/h29-exact-deal.txt`): the share is again 0.0005, now with no random error, and below 0.01 when failing base twins
   are matched too. So lists with no link to failure types rarely give such a lead. A small share ties it to something that drives of one type share, which may be the road or the inserted object; it cannot say which. Read it beside +0.039 and not beside 0. That mean is not the part of the lead that routes cause. The check holds the 16 pairs fixed, and H29's
   interval starts at 0.035. The rival is weak there: B3-behaviour's 0.072 is no better than its own mean on dealt units, 0.069 (main deal, share 0.37), so its list shows no link to failure types beyond the
   deal, which does not show that it has none. Captions score 0.165 against 0.107 (share 0.0001). With the matched deal the two means are 0.078 and 0.117 (`h29-matched-recount.txt`). So the check shows that captions follow the
   types there, or what drives of one type share, and not that they beat a rival that follows them too (review r69). H29's lead is not shown over the
   infraction log (+0.050 [-0.006, 0.094]; matched share 0.020, but 0.063 in a wider deal), as on the test pool. The log leads behaviour too (+0.043, matched share 0.003, 0.06 with base twins matched). Two more planned secondaries include 0 (the order-free score and the 73
   pairs of closed-loop round 2 alone). Post hoc, the size of the lead depends on B3-behaviour's list: four of its ten
   places add almost nothing, and without them the lead is +0.048 [-0.033, 0.126] (`results/h29/rival_places.py`). The small share does not rest on those places: without them the matched deals give -0.003 on average and 0.014 of them reach +0.048
   (0.067 when the failing pairs of no unit are shuffled in too). Say both, because the interval includes 0. Behaviour without those places still scores no better than on dealt units (0.117 against 0.120, share 0.56).
   The routes are the test pool's, and captions may win because the describer names the inserted object (D64, below). H28 and H29 read
   differently, which does not show that the models differ. The table by type is private until Chris agrees.
   Post hoc (D62, protocol 7a91cbdc, measured, `results/h21/d62-wasted-list-places/report.md`; it is in the NeurIPS mock paper): by the
   rule of H29's list check B3-behaviour wastes 1 to 4 of its ten places on the five SimLingo pools stored here, and m23 and captions
   (stored on three of the pools) none. Without them 1 of the 4 leads over B3-behaviour that were above 0 no longer is (B3-infraction on seeds 30 and 31, now +0.031
   [-0.001, 0.068]), and H28's caption lead goes from +0.021 to +0.007 [-0.029, 0.049]. Outside those leads, the second descriptions' caption lead
   on seeds 30 and 31 no longer clears 0 either (+0.042 [-0.004, 0.098]). No locked word changes, and the three test
   pools are still unchecked.
   Post hoc (D63, protocol 27d75982, measured, `results/h21/d63-dealt-units-null/report.md`; it is in the NeurIPS mock paper): with the failing pairs dealt into random units and both lists kept, captions still
   lead B3-behaviour by +0.019 to +0.031 on average on H28's three pools (matched deal). On seeds 27 to 31 47% of 10,000 matched deals reach the printed lead (30% in the main deal), on 27 to 29 10% (8%), and on 30 and
   31 0.2% (0.3%). Code audit r56 dealt 1,000,000 times and got the same shares, but 0.3% in both deals on seeds 30 and 31. So H28's primary lead is one that random units often give, as its word `not_shown` already allowed. Alone, captions and B3-behaviour each score above at least 99% of deals there, so both lists follow failure types
   or something that drives of one type share. The share does not compare the two. The main deal failed its planned calibration check: with matched deals standing for no link, 0.05 or less came in 3% to 20% of tries, the large rates on seeds 27 to 31. The matched deal was
   preferred only after that was seen. Code audit r56 (`results/h21/code-audit-20261228-r56.md`) keeps D63 and tested the matched deal on lists built from the drives' real features: 0.05 or less came in 4.5% to 5.7% of tries for lists that follow routes and no type. It came in 7.4%
   on small pools when one list strongly follows how often a pair fails, base twins included, which is more than captions do on SimLingo. That test did not find the main deal's fault again, so it is weak evidence. No correction is made for the 26 leads looked at.
   Post hoc (D64, protocol 56bcea3d, measured, `results/h21/d64-object-words/report.md`; it is in the NeurIPS mock paper): the words for things and vehicles were cut from the stored descriptions, and what is left was sorted into ten groups by counting words. **On SimLingo (H28, seeds 27 to 31) the word is `both`:**
   those groups still follow the failure types (0.137 against 0.102 on average with matched deals, share 0.0001), but losing those words costs more than losing as much other text, and what is left may be the road in part (code audit r57, `results/h21/code-audit-20261228-r57.md`). The caption lead is not shown on that pool. **On TF++ (H29) the word is `cannot tell`,** because two sets of
   random starts disagree. There groups from the full text lead B3-behaviour by +0.075 [0.030, 0.123] (matched share 0.001), and the lead is not shown without those words (+0.026 [0.001, 0.059], share 0.119, where the plan asks for 0.05 or less). Neither word on TF++ is firm: 5 of 20 other sets of random starts do show that lead (a second reader's recount, `h29-second-read.txt`).
   On SimLingo pools cut to H29's shape, 5.0% [2.8%, 8.1%] of lists with no link to the types still get a share of 0.05 or less from at least 10 of 20 sets of random starts, as H29's groups without those words did, so `cannot tell` stands (code audit r57).
   So the study may not say that captions win by understanding the failure rather than by naming the object, nor that they win only by naming it. Not shown is not absent, the plan makes no general claim from two words that differ, and no test compares the models.
   Post hoc (D72 and D74, plans locked first, measured, H28's drives, looks 34 and 35): **captions and behaviour also build their lists of groups by different rules.** With both lists in one shape (the grouping tools still differ) the lead on seeds 30 and 31 goes from +0.056 [0.013, 0.111]
   to +0.031 [-0.025, 0.081] if behaviour gets separate groups like the captions' (as planned; the word is `cannot tell`), or to -0.008 [-0.044, 0.030] if captions get nested groups like behaviour's (`most of the lead goes`, a word given once the numbers were known). On seeds 27 to 31 no lead was shown to begin with (`results/h21/d72-one-grouping-rule/report.md`). Without a signal in either list the interval rule names a winner in 89 to 460 of 1,000 tries with
   the printed lists, in 0 to 29 with separate groups for both rows (`repairs the no-signal count`) and in 26 to 130 with nested groups for both (`does not`). A fair rule gives about 50. **Neither form makes the rule safe, and `repairs` is not a repair of the rule:** both have the label `misses a lead of 0.05`. A planted true lead of 0.05 is found in only 395 to 896 (separate) or 506 to 956 (nested) of 1,000 tries if one row
   knows something, and in fewer than half if both do. If both rows know the types equally well, the rule still names a winner in 30 to 103 tries (separate) or 26 to 98 (nested). The finds of the two forms may not be compared as if one saw better, because nested lists also name captions without a signal. Why the counts change was not tested (`results/h21/d74-false-winners-equal-lists/report.md`). The test pools are unchecked.
   Post hoc, on made-up pools only, so none of the 65 counted checks and no look at H28's drives (D69 and D76 to D79; all are in the NeurIPS mock paper): how many failing pairs would a clear test need? With six seeds the matched deal finds that a list names the type of 30% of the failing drives, in at least 80% of tries, from 32 to 80 pairs on, depending on the number of types and on whether all drives of a pair name it together (D69, `results/h21/d69-smallest-usable-test/report.md`).
   **A clean answer costs more** (D76, plan a050160c and its repair 7ea147d2 locked first, two programs, `results/h21/d76-price-of-a-clean-answer/report.md`): an interval above 0 if the true lead is 0.05 and within 0.03 of 0 on both sides if there is none, each in at least 80% of tries, takes at least 200 failing pairs with ten types if both methods know the types well (the limit lies somewhere from 160 to 200; at least 60 if only the
   interval's length counts), and at least 60 or 40 if they know little or nothing. By arithmetic from the wider scatter of leads on H28's drives these are 962, 288 and 192, which is no run, and D77 (below) shows that this arithmetic was too high. With two or five types 400 pairs were not enough if both methods know little or much; if they know nothing, 60 to 160 were. And at no size that was run does the interval hold the true lead between two methods as often as the plan asks (890 of 1,000 tries for two equal methods at 200 pairs, 669 in the worst case,
   where 950 are promised). So the paper may not recommend this interval for a "no lead" at any size. The true lead there also averages over new texts and groupings; for two given lists nothing was measured. "At least" is the plan's rule and no proof: with five types and six seeds the number fell from over 240 pairs to 160 when both methods knew the same pairs. Fail2Drive's ten largest types hold 65 route pairs. No number of D76 may stand for a real pool.
   **Why real leads scatter more, and the price with that scatter** (D77, plan 97edbd67 and its repairs 461da723 and f18078b8 locked first, two programs that agree, `results/h21/d77-scatter-of-leads/report.md`; post hoc, made-up pools and stored totals, no look at H28's drives): the 2.19 of D76 compared unlike lists. If the made-up lists know the types as much as H28's do, real leads scatter 1.61 times as widely. If the six lists of a row also agree with each other as much as H28's do, it is 1.05, and with four more features of H28's pools 1.00. The planned word is `explained by feature 1`, with the mark `hangs on the lists' knowledge`:
   if each drive names its type for itself, the ratio stays at 1.21. This is enough in a made-up world and shows no cause on real drives. On pools with these five features and ten types a clean answer takes 320 failing pairs if both rows are grouped like captions, and 560 if both are grouped like behaviour's one tree (with one traffic seed the 560 lies on the 80% bar). The word is `the arithmetic was too high`. Captions against a tree: D78 and D79, below. No size up to 1,600 pairs makes the usual interval hold the true lead between two methods as often as the plan asks.
   D67's sentence `holds` on such pools. D69's "32 to 80 pairs" is `at the line`, and its shares for our own test sizes get smaller, for example 53% to 41% at H29's.
   **The paper's own comparison, captions against a tree** (D78, plan aa314dbe and its repair f014474e; D79, plan 4c59c984 and its repair 30ee543d; all locked before any program; two programs for each study; `results/h21/d78-captions-against-a-tree/report.md`, `results/h21/d79-nested-lists-like-the-real-ones/report.md`; post hoc, made-up pools and stored totals): against a tree that is cut once a clean answer takes 560 to 800 failing pairs with ten types, if "no lead" means equal mean scores (`at the line` in D78, 800 in both programs of D79); the case in which behaviour names the type of 60% of the pairs decides this price.
   Against nested groups, the kind that the paper prints for behaviour, the answers hang on how the made-up list is built, so **two versions stand side by side.** D78's list has the stored group sizes but only about half the real list's signal (its score above the chance level: 0.025 against 0.049 on average over H28's three pools), and without a signal in either row the rule names captions against it 2.5 to 2.8 times as often as against the real one (`nested list unlike H28's`).
   D79's list was given the real signal and then passes seven tests that did not set it (`matched, and passes`, with the mark `sizes vary more than D78's`; 1.4 times as often). It is a second version and not a better one: its strengths are fitted, and luck alone could have made the gap that they close (`luck could do it`). Measured on made-up pools, both programs of each study:

   | Behaviour's list nested | D78's list | D79's list |
   |---|---|---|
   | Price of a clean answer, ten types, behaviour names 60% of the pairs | about 400 (`between the two forms`) | no size up to 1,600 was enough (`dearer than two one-cut trees`; D82, `at the line`: best 794 of 1,000 clean tries where 800 are asked) |
   | The same if it names 30% (against one cut) | at most 160 (at most 160) | 400 to 560 (240 to 320) |
   | Both rows score the same on average: captions named on pools with the totals of our six tests, 2.5% are due | 20% to 42%, `not fair` on all six | 5% to 20%, `not fair` on five, `in between` on H29's |
   | A true lead of 0.05 found there | 50% to 80% | 32% to 46% on five, not reachable on UniAD's |
   | Both rows name 60% of the pairs (ten types, 320 and 560 pairs): captions named; their true lead | 98% to 99%; 0.055 | 39% to 55%; 0.013 to 0.017 |
   | Both rows score the same: middle of the interval above the lead; the same with the choice of best groups held | 0.013; -0.001 | 0.006; 0.000 |

   **What holds with both:** the 560 to 800 pairs against one cut; the rule names captions too often at the same score on at least five of the six pools at D78's strengths (behaviour names 60% of the pairs on H28's pools and SimLingo's test pool; on H29's and UniAD's D79's list names none, while D78's had to be raised to 73% and to 59% to 64% to reach the same score); with ten types and 60% named by both rows `the form alone names the captions`, although D79's tree also tells counted failures from the others and so knows more; and at the same score and 60% the interval holds the true lead in only 54% to 79% of tries on the six pools, where 95% are promised.
   **What does not hold:** the price against nested groups, the size of every share, and how often a true lead of 0.05 is found. With D79's list the share at the same score also hangs on what behaviour names: it is 1% to 3% on H28's three pools if behaviour names no type (`fair enough`). With D78's list that case cannot be tried, because captions that name nothing already score more than such a list. It was raised to 31% to 73% of the pairs there, and the word is `not fair` on every pool. If both lists name 60% of the pairs or more, the share is 29% to 30% (D78) and 19% to 21% (D79) on H29's pool, and 41% to 44% and 32% to 34% on UniAD's. With the tree cut once in place of the nested list it is 1% to 10% with both, and a true lead of 0.05 is found in 25% to 80% (D78) and in 23% to 43% (D79, not reachable on UniAD's pool). If both rows name 60% of the pairs, captions score about 0.015 more than D78's one cut and 0.005 to 0.007 less than D79's.
   **Against nested groups on these pools the interval lies too high because the best group of each type is chosen anew in every draw** (`yes, the new choice makes the shift`, both versions, both programs). This is not the whole lean, and whether `the shift makes the lean` gets no word for D79's list, because its two programs differ there. With intervals centred on the lead, captions are still named in 14% to 18% of tries on four of the six pools (D79's list) and in 6% to 17% on all six (D78's). What makes the rest was not tested, and neither the held choice nor the centred interval is a method.
   So the leads on SimLingo's and UniAD's test pools may be weaker evidence than their intervals say. On SimLingo's this hangs on what behaviour's list knows there (3% to 4% with D79's list if it names no type), and on UniAD's the word turns to `fair enough` with the tree cut once. All of these are words about made-up lists, never the power of a real test, and no printed lead is corrected with them. Section 4.1, Section 6 and Appendices E and G of the mock paper carry both studies.
   **Outside driving, a first look** (D81, plan 1372c35d and its repair 93a79507 locked first, two programs that agree in every try, `results/h21/d81-false-winners-on-digits/report.md`; post hoc, scikit-learn's 1,797 handwritten digits, group makers written by us, no drives): the word is `not shown`. With shuffled digits the rule names a winner in 0% to 99% of 2,000 tries for eight pairs of unlike lists, where a fair rule would in 5%.
   The rate is shown to be above 5% for 6, 4 and 2 of the eight pairs on the failures of three classifiers, and at or below 5% for 2, 4 and 5. The bar was four above on each, and linear discriminant analysis (88 failures) missed it. With the simpler score it is 5, 0 and 3. Two lists of equal form and sizes give at most 2 winners of 2,000, so a count below 5% is no sign of a fair rule.
   The planned check found no reason for the differences between pairs. A look after the counts finds D79's shift here too: with the best groups held at most 0.0012 of up to 0.021 is left. There are two ways to take the shift out. With intervals centred on the lead 7, 7 and 0 pairs are above 5%, and with held groups 7, 6 and 0. On the third pool they disagree about the winners: 467 as counted, 473 with centred intervals, 103 with held groups (code audit r58). So the rule can err outside driving, but neither "general" nor "driving only" is shown. One small data set cannot say how common this is, and no published method was tried.
   On five fresh SimLingo seeds (27 to 31, H28, locked first) the lead is +0.021 [-0.027, 0.062], `not_shown`, and a second set of
   descriptions (post hoc, plan locked first) gives +0.023 [-0.014, 0.067]. H28 does not show that this lead differs from the
   test pool's +0.038 [0.006, 0.077], and it covers SimLingo only. Without PedestriansOnRoad, the unit that carries m23's fresh
   levels (item 8), the lead barely moves (+0.022 [-0.033, 0.070]); on the test pools this is unchecked. Post hoc, scored without
   regard to group order, captions lead by +0.106 [0.033, 0.174], but not without the Animals unit (+0.069 [-0.009, 0.131]).
   Ranking groups by size is not shown to cause the small lead: a random order scores about the same (0.182 against 0.167;
   post hoc, `results/h28/check.md`). Code audit r37 rescored H28 with separate code and matched every stored cell
   (`results/h21/code-audit-20261224-r37.md`). It found that caption groups of equal size are ranked by name: with the reverse
   order on ties (post hoc) the lead is +0.016 [-0.029, 0.059], and no pool's word changes; on the test pools this is unmeasured.
   Post hoc (D46, protocol 5d733478, measured, `results/h21/d46-h28-seeds-units/report.md`; review r52 put it in the NeurIPS
   mock paper): no single seed carries the five-seed lead (leaving one out moves
   it by -0.016 to +0.006, and every interval includes 0). One unit, CustomObstacles, carries it on all three fresh pools
   (share +0.027 of +0.021; without it the lead is -0.010, a locked secondary of H28). PedestriansOnRoad does not
   (caption ratio 2.44, 2.36 without it), and with any one unit left out the caption ratio stays above 1.9 on every fresh pool.
   The `replicates` on seeds 30 + 31, a secondary pool, goes with that pool's own groups and units
   (+0.003 [-0.033, 0.047] with the five-seed ones).
   Post hoc and descriptive (D47, protocol 0e5bb005, measured, `results/h21/d47-customobstacles-share/report.md`; reported
   although gate G3 failed, which the protocol says stops the run; recounted by code audit r41,
   `results/h21/code-audit-20261224-r41.md`; review r54 put it in the NeurIPS mock paper and names the failed gate there):
   inside CustomObstacles the caption share comes from one group per run that names hitting a static obstacle
   (Jaccard 0.30 to 0.48 at rank 1 to 3, against B3-behaviour's best 0.18 to 0.20 at rank 9 or 10), so from a better match, not
   an earlier one. It is spread over the unit's pairs (7 to 10 of 10 must go to bring it to 0, whether removed routes get
   weight 0 or the pool is rebuilt). It moves by at most 0.004 under the reverse tie order, and the second description round
   puts it in the same groups.
   Post hoc and descriptive (D48, protocol ff9cc553, measured, `results/h21/d48-h28-metric-interval/report.md`; recounted by
   code audit r40, `results/h21/code-audit-20261224-r40.md`; review r53 put it in the NeurIPS mock paper): H28's
   five-seed lead stays `not_shown` under all four interval methods (percentile, BCa, pair-and-seed and two-stage clusters), both tie orders and six percentile bootstrap seeds on the locked rank-averaged metric, and at top-1
   (+0.014 [-0.015, 0.034]) and top-5 (+0.009 [-0.055, 0.070]). Only top-10 puts it above 0 (+0.106 [0.033, 0.174], known from
   H28's post hoc order-free score), where the caption's best matches for Animals and PedestriansOnRoad sit in groups 6 to 10
   in four of six runs. On the secondary pools, the `replicates` lead on seeds 30 + 31 is +0.002 at top-1 and -0.041 at top-5,
   and its rank-averaged lead includes 0 under BCa and two-stage clusters with reversed ties. The `not_shown` on seeds 27 to 29
   becomes `replicates` only under pair-and-seed clusters, which prereg A1 rules out. No variant is a read.
   Post hoc and descriptive (D49, protocol fb468311, measured, `results/h21/d49-h28-other-rivals/report.md`; recounted by
   code audit r42, `results/h21/code-audit-20261224-r42.md`; review r54 put it in the NeurIPS mock paper):
   the caption row ties B3-infraction on seeds 27 to 31 because B3-infraction matches it on CustomObstacles (0.346 against
   0.352), the unit that carries its lead over B3-behaviour (catch-up +0.026 [0.012, 0.045], more than B3-infraction's whole +0.021 over B3-behaviour); no unit's share
   of the tie is above or below 0, and it includes 0 with any one seed or unit left out. It trails m23 because of
   PedestriansOnRoad (share -0.077 [-0.116, -0.025] of -0.048; m23 scores 0.742 there); without that unit the caption row
   leads m23 at the point on all three fresh pools (+0.034 [-0.016, 0.080]; on seeds 30 + 31, +0.112 [0.040, 0.186]).
   Post hoc and descriptive (D50, protocol e1da2892, measured, `results/h21/d50-h28-pair-influence/report.md`; recounted by
   code audit r43, `results/h21/code-audit-20261225-r43.md`; review r56 put it in the NeurIPS mock paper): no single
   Fail2Drive pair carries H28's five-seed lead (leaving one of 100 out leaves +0.013 to +0.031), but two FullyBlocked pairs
   hold up three quarters of it (+0.015 of +0.021), and with three of that type's four pairs removed it is -0.034, mostly
   through a one-route B3-behaviour group (groups fixed; the only such set of up to three pairs, by code audit r43's
   exhaustive search; both of code audit r38's readings agree); CustomObstacles' share is spread over its ten pairs, which
   pull both ways.
   Post hoc and descriptive (D51, protocol 63a1934e, measured, `results/h21/d51-h28-pair-collapsed/report.md`; recounted by
   code audit r44, `results/h21/code-audit-20261225-r44.md`; review r57 put it in the NeurIPS mock paper): when the seed copies
   of each Fail2Drive route count once (D26's any-copy rule), the five-seed lead over B3-behaviour is +0.021 [-0.049, 0.072],
   as at route level (+0.021 [-0.027, 0.062]). The protocol's fixed headline, "sign flips", comes only from caption minus
   B3-infraction, which moves from -0.0002 to +0.004 [-0.030, 0.042]; the caption row still trails m23 at the point (-0.042
   [-0.113, 0.045]). But FullyBlocked turns against the caption row (term +0.014 to -0.009), mostly because B3-behaviour's
   one-route `f2d-30` group then holds a quarter of that unit, and CustomObstacles' term (+0.043) is more than the whole lead;
   both directions hold whichever caption runs are the middle two (code audit r44). Under the majority rule the lead is +0.005,
   and the top-10 lead includes 0 only when twin routes merge with their pair (+0.087 [-0.023, 0.172]).
   Post hoc and descriptive (D52, protocol 273598c3, measured, `results/h21/d52-h28-seed-count/report.md`; recounted by code
   audit r45, `results/h21/code-audit-20261225-r45.md`; review r58 put it in the NeurIPS mock paper): scored on all 31 subsets
   of the five fresh SimLingo seeds with the five-seed groups and units, caption minus B3-behaviour includes 0 on every subset.
   Its mean per size is +0.014 to +0.021 when a group that a seed cut empties keeps its place, as the scorer does, and +0.009
   to +0.021 when such groups are dropped. The five-seed point lies inside every smaller size's range under both. The interval
   narrows more slowly than 1/sqrt(seeds) (mean width 0.124 on one seed, 0.089 on five; log-log slope -0.19). The protocol
   guessed this because the same pairs are resampled at every size (100, or 99 on the seven subsets drawn only from seeds 28 to
   30; fact check F7), but that reason is not tested. Caption minus B3-infraction stays near 0 and minus m23 near -0.048 at
   every size.
   Post hoc and descriptive (D53, protocol 4e1aa9bb, measured, `results/h21/d53-h28-run-count/report.md`; recounted by code
   audit r46, `results/h21/code-audit-20261226-r46.md`; review r59 put it in the NeurIPS mock paper): no grouping run carries
   the caption lead. Each of the six runs leads B3-behaviour on its own by +0.012 to +0.029, every interval including 0, and
   leaving one run out moves the locked +0.021 by at most 0.0005. The run-to-run range (0.017) is a fifth of the interval width (0.089), and all
   63 run subsets include 0. On top-10 the runs split: the four that keep people and animals apart lead by +0.104 to +0.119,
   above 0, and the two that merge them lead by +0.031 and +0.039, including 0.
   Post hoc and descriptive (D54, protocol 2e25a8c4, measured, `results/h21/d54-h28-size-null/report.md`; recounted by code
   audit r48, `results/h21/code-audit-20261226-r48.md`; not a significance test; review r61 put it in the NeurIPS mock paper,
   and review r62 gave it code audit r48's wording): the caption groups' sizes alone give neither the caption row's score
   nor its five-seed point lead. With each run's groups, their order and each group's route count on every seed kept, and
   random members from the same seed (10,000 draws, routes fixed), the relabelled row scores 0.073 [0.068, 0.077], just above B1 random (0.069, near the null's 4th percentile). No draw reaches B3-behaviour
   (0.147) or the real caption row (0.167). At the null median the members add +0.095, and the sizes alone fall 0.074 short of
   behaviour (point numbers). This says nothing on whether the lead is real: H28 stays `not_shown` (+0.021 [-0.027, 0.062]).
   Post hoc and descriptive (D55, protocol 83e6b9a6, measured, `results/h21/d55-h28-rival-size-null/report.md`; recounted by
   code audit r49, `results/h21/code-audit-20261226-r49.md`; not a significance test; review r62 put it in the NeurIPS mock
   paper, which on 2026-12-29 counts 65 reported post hoc checks and at least ten more that it does not report): B3-behaviour and
   B3-infraction also score above every one of 10,000 random relabellings that keep their own groups' places, sizes and
   overlaps on every seed, with the routes held fixed. Their nulls have medians 0.069 and 0.073 (the middle 95% of draws lie
   between 0.063 and 0.082, and between 0.065 and 0.084), against real rows of 0.147 and 0.168, and the caption row's null
   median is 0.073. So the caption row's margin over its null exceeds B3-behaviour's by +0.017 of the +0.021 lead and differs
   from B3-infraction's by 0.0004 (points, no interval). This says nothing on whether the lead is real: H28 stays
   `not_shown`.
2. **What held on the blind model (post hoc, descriptive).** Score over the best-size random floor, UniAD level as
   a share of the SimLingo level (SimLingo is the pool the search was developed on, so in-sample): img-mean 116%,
   query-mean 101%, caption 93%; B3-infraction 61%, B3-behaviour 45%, m40 36%, B7-pool 35%, m23 27%
   (`results/h21/chance-floor/chance.json`, `docs/research/comparison-table.md`). m23 fell furthest; m40 fell about as much
   as the unsearched B7-pool. Both finalists ended below the floor, but so did B7-pool and B3-behaviour, so selection cannot be separated
   from the model change. On TF++ (the finalists' first held-out model) query-mean ranked below behaviour, so the
   pattern is not general. Critic review 2026-12-07 removed the earlier "the search overfit" claim.
   Leave-one-seed-out check inside SimLingo (protocol 39b0b30, result f62cb5e): selection inflation +0.042, -0.058,
   +0.008 over 53 candidates, mixed signs, so no conclusion; m23 stays on top in most folds. Weak test: candidates
   built after 2026-11-19 had all three seeds visible. m23 and m40 were frozen on scores from SimLingo's test pool (seeds 101 to 106) and dev
   seed 24, and on no score from seeds 25 and 26; whether
   seeds 25-26 outcomes were seen before the freeze is unrecorded (results/h21/freeze-provenance.md).
   The same check on the fresh three-seed H27 pool (D19, protocol 09f98d9, results/h21/h27-selection-inflation/)
   also shows no consistent drop: +0.012, -0.025, +0.006 over 9 stored groupings (measured), but there, on the
   prereg primary units, m23 wins no fold and its ingredient m15-source wins all three; on the reports' three units
   m23 wins all three folds (+0.019, -0.012, +0.013). Decomposing that lead on the full pool (D21, post hoc,
   protocol 911673e, measured) reads "delay" by the fixed rule: m15-source leads m23 by 0.027 (0.262 against 0.234,
   just over the 0.02 bar), +0.034 of it because m23's round robin places m15-source's own axes later (dropped axes
   +0.010, route-L8 −0.017), the same on each seed; 55% is PedestriansOnRoad, where both rows hold the same 9-route
   axis but m23 puts it third instead of second (`results/h21/h27-m15-vs-m23/report.md`). (Superseded in part
   2026-12-14: D21 had no interval, so "leads by 0.027" is a point estimate only; the next sentence finds the lead
   not shown.)
   A pair-bootstrap interval on that lead with the stored axes held fixed (D23, post hoc, protocol aade95c, measured)
   reads "not shown": +0.027 [-0.012, +0.056] includes 0, while the delay term alone is shown at +0.034
   [+0.014, +0.059] (`results/h21/h27-m15-vs-m23-ci/report.md`). The interval covers route resampling only, not
   refitting the groupings.
3. **Behaviour monitoring is at chance on the blind model** (0.95x, post hoc, `results/h21/chance-floor/report.md`),
   so "beats behaviour" is a weak bar there.
4. **Targeted retraining did not measurably help PlanT 2.0** (+1.0 points [-4.1, 8.0], p 0.43). Layout
   collisions dominate (581 of 821 infractions for the released model), and targeted arms had more of them
   (A2 627, A3 664).

5. **Fresh seeds (H27, protocol-first, locked read `no_conclusion`; item 8 reads two more seeds).** On unseen SimLingo seeds 27 and 28, m23's
   ratio is 1.27, below every two-seed dev pool (1.64-2.00) and the lowest same-size dev draw (1.33);
   m40 1.38. The unsearched infraction log is at 1.89, just below its dev-pool range (2.00-2.18). The direction would fit selection inflation, but the infraction
   log also fell and the locked rule reads no conclusion; the unit set changed, and seed 28 drove on A5000s (`results/h27/report.md`).
   A third fresh seed (29), read descriptively under a pre-run amendment, gives m23 2.78 on the three-seed pool
   (in-sample three-seed 2.11), m40 2.00 (1.86) and the infraction log 2.11 (2.38); every interval against
   behaviour includes 0 (`results/h27/report.md`, Three-seed read). A post hoc fixed-units rescore (protocol first,
   descriptive; the locked decision stays `no_conclusion`) puts the larger share of that rise on the third seed: on
   the four shared units m23 goes 1.35 to 2.92, the units move it 0.08 to 0.69 on a fixed pool, and the infraction
   log stays at 1.89-2.23 in every cell. One pool per size and no intervals, so seed and pool size are not separable
   (`results/h27/fixed-units/report.md`).
   Scoring every two-seed subset (post hoc, protocol first, descriptive, measured) puts the rise on seed 29, not on a
   third seed: m23 is 2.79 on seeds 27 + 29 and 2.66 on 28 + 29 against 1.27 on 27 + 28, both paired differences
   against 27 + 28 have intervals above 0 (+1.52 [+0.31, +2.24], +1.39 [+0.38, +1.78]), the same holds on the four
   shared units, three seeds add no clear rise over either seed-29 pair, and the infraction log shows no seed-29 rise;
   with three seeds "seed 29 is high" and "27 + 28 is low" cannot be told apart (`results/h21/h27-seed-pairs/report.md`).
   Item 8 adds a pool without seed 29 that also reads high, so a high reading does not need seed 29 (added 2026-12-24).
   Three earlier two-seed checks rerun on the three-seed pool (D27, post hoc, protocol 40294856, measured, axes fixed
   in every draw): two do not carry over. m23's difference from H21b at matched size is +0.67 [−0.21, +1.38], so the
   two-seed "outside H21b's noise" reading (−0.70 [−1.70, −0.16]) does not hold on three seeds, and B3-infraction no
   longer clears B3-behaviour under either metric. The third names the same carrier with the sign flipped:
   PedestriansOnRoad, which carried 70% of the two-seed drop, carries 112% of the three-seed rise through a 9-route
   axis of pairs f2d-86 to f2d-89 (`results/h21/h27-three-seed-robust/report.md`; corrected 2026-12-19: this sentence
   read "do not carry over for m23" for all three, while the protocol labels the carrier check "agrees").
   That 112% is a point share (D37, post hoc, descriptive, protocol be8b607b, measured, axes fixed): the PedestriansOnRoad term
   is +0.749 [−0.036, +1.554], its interval includes 0, and with that unit left out of both pools m23 reads 1.50 on
   three seeds against 1.78 on H21b, so the rise over H21b turns into a fall; leaving out any other unit keeps it
   (`results/h21/h27-three-seed-unit-decomp/report.md`).
   A second scorer written from the prose definitions alone, sharing no code or random stream with D27, reproduces it
   (D28, descriptive reproduction, not a new post hoc check, protocol 31abe4ef, measured,
   `results/h21/d27-repro/report.md`): of 207 numbers, 199 match within tolerance, 8 are Monte Carlo noise (5 bootstrap
   interval ends, 3 per-unit floor ratios) and none mismatches; m23's gap is +0.668 [−0.242, +1.429], "includes" on all
   five runs. Two of 33 counts and labels differ, both edge-band labels whose interval ends match.
   Seeds 28 and 29 drove on A5000 GPUs and seed 27 on A40s (Savio job records, read 2026-12-14; two reports said A40
   for seed 29 until then). So 28 + 29, the only pair of these three seeds with no A40 seed, is high, and A5000 seeds alone do not make a
   pool low; seed 28 and GPU type still cannot be told apart (`results/h21/h27-seed-pairs/report.md`). With seeds 30
   (A5000) and 31 (A40), m23 is 2.51 on the A5000 pair 28 + 30 and 1.51 on the A40 pair 27 + 31, each GPU type has two
   of these seeds, and the gap cannot be pinned on the GPU (descriptive, `results/h27b/report.md`; added 2026-12-24).
   Rereading the locked two-seed ratio at window W 20 or 50 and top-k 5, 10 or 15 (post hoc, protocol first,
   descriptive, measured) shows the read depends on both settings: m23 reads `fell` at W 50 / k 5 (1.14) and `held`
   at W 20 / k 15 (1.73), each within 0.07 of a bar and inside its own ratio interval, so the locked setting sits
   between two readings rather than another setting giving a firm one (`results/h21/h27-window-topk/report.md`).
   The three-seed reading (m23 above B3-behaviour at the point, that interval including 0, ratio at or above 1.7)
   holds at W 50 for k 5 to 15 and in every leave-one-seed-out fold on fixed three-seed axes, breaking only at D17's
   refit W 20 / k 5 (1.44, recorded from D17); without seed 29 it rests on groups fit with seed 29 (1.93 fixed, 1.27
   refit, recorded from D15), and fixed and refit axes differ in both directions (dropping seed 28: 2.14 fixed, 2.79
   refit). D27's "no row clears B3-behaviour" depends on the seeds: B3-infraction clears it when seed 28 is dropped
   (+0.039 [+0.003, +0.087]), and its lower end sits on the edge band when seed 29 is dropped (+0.002) (D29, post
   hoc, descriptive, protocol 3e2f5b93, measured, `results/h21/h27-three-seed-sens/report.md`).
   Bias-corrected intervals (post hoc, measured) lift the seeds-25-26 pool's m23 lower end to 1.54 (BCa) or 1.44
   (basic), above H27's 1.27, so the percentile "inside its range" reading does not survive a bias correction; read
   it as that, not as "H27 is below", since the correction can overcorrect and every BCa upper end is unstable
   (`results/h21/bca-floor/report.md`). A later coverage test on real 50-pair H21b sub-pools (post hoc, measured)
   found that BCa and basic do overcorrect in m23 (lower-end miss 0.123 and 0.103 against 0.025) while the percentile
   end never did, so the "inside" reading stands and the reversal does not (`results/h21/interval-calibration/report.md`).
   The same test on the three-seed H27 pool (post hoc, protocol first, measured) again finds no method calibrated and
   a percentile lower end that never overcorrects, but it does not show both corrections overcorrecting m23 (BCa 18
   and basic 15 lower-end misses of 300; both do overcorrect m40 on both pools), so the "inside" reading keeps its
   support on two pools while "the reversal does not stand" rests on H21b alone
   (`results/h21/h27-interval-calibration/report.md`).
   Bias-corrected intervals on the three-seed pool (D34, post hoc, descriptive, protocol 46f6842f, measured,
   `results/h21/h27-three-seed-bca/report.md`) keep m23's floor ratio above 1 under all three methods (BCa
   [2.40, 3.57], basic [2.43, 4.04]; every single-pool BCa upper end is unstable), but the paired
   H21b-minus-three-seed m23 gap, −0.67, includes 0 under percentile [−1.38, +0.21] and basic [−1.55, +0.04] and not
   under BCa [−1.68, −0.10], so "three seeds above H21b" depends on the interval method (corrected 2026-12-20: this said no coverage test had
   scored a paired gap; D39, next line, has).
   A coverage test on that paired gap (D39, post hoc, descriptive, protocol 8d5ca84d, measured, 300 real 50-pair
   sub-pools with the rows refit on each) gives the protocol's case 1, clear on raw ends too: BCa's upper end sits too
   low, so its "below 0" is not supported, and the test supports the percentile and basic reading that the gap is not
   shown; m23 upper-end miss rates against 0.025 were percentile 0.007, basic 0.110 and BCa 0.123 (on these rescaled
   ends no method is calibrated on the gap; on raw ends the percentile interval is, two-sided 0.93;
   `results/h21/paired-gap-coverage/report.md`; corrected 2026-12-21: this read "no method is calibrated on the gap",
   which review r45 found true on rescaled ends only).
   The same test at 30 and 70 pairs (D41, post hoc, descriptive, protocol 6629ece9, measured, 100 sub-pools per
   size) gives outcome 1 of its fixed rule, not clear: BCa's m23 upper end still sits too low on rescaled ends at
   30 pairs (11 of 100, 0.110) and 70 pairs (14 of 100, 0.140), so D39's reading of D34 stands, but at 70 pairs
   raw ends do not repeat it (7 of 100, case 3) and the spread ratio (1.06) favours the raw ends; the control does
   not repeat it at either size (`results/h21/paired-gap-coverage-size/report.md`).
   At the full 100 pairs, a double bootstrap (D42, post hoc, descriptive, protocol 201f1bad, measured, 200 outer
   pools drawn with replacement from the observed pairs, rows refit on each, 500 inner draws) finds no method
   calibrated on m23's gap: every lower end sits too high (percentile 30, basic 43, BCa 36 misses of 200), while
   BCa's upper end missed 12 of 200 (0.060), one short of the call, so it gives case 3 and does not repeat D39's
   reading of D34 at 100 pairs, nor reverse it; this holds only in the bootstrap world, and with stored axes held
   fixed all three methods are calibrated on m23's gap (`results/h21/paired-gap-double-bootstrap/report.md`).
   That case 3 rests on one random floor draw (code audit r36, post hoc, measured, added 2026-12-23): with only the
   outer points' floors redrawn, BCa's upper end misses at least 13 of 200, which is case 1, in 18 of 20 independent
   streams, so D42 is no evidence against D39's reading; the lower-end calls do not depend on it
   (`results/h21/code-audit-20261221-r36.md`).
   D42 rerun with a new base seed and one independent random stream per purpose (D43, post hoc, descriptive, protocol
   911af721, measured, 200 outer pools) does not keep D42's call: BCa's m23 upper end missed 15 of 200, over the bar of
   13, so the case is 1, not 3. All 18 refit counts stay inside D42's intervals, and putting the shared stream back
   leaves case 1 (16 of 200), so the flip is not shown to come from the stream; the case number at 100 pairs is not
   stable under a new seed. No method is calibrated with refit rows, as in D42, but with fixed axes only the percentile
   method is calibrated on m23's gap (`results/h21/d42-seed-streams/report.md`). The mock paper prints this gap the other
   way round (three seeds minus H21b), so an upper end here is a lower end there.
   m23 and m40 were frozen on scores from SimLingo's test pool and dev seed 24: for seeds 25-26 the audit
   says "cannot tell whether outcomes were read, not used by the selection" (`results/h21/freeze-provenance.md`).
6. **Lane T (TF++) retraining: A2 below A0 but misses the Holm level; A1 and A3 dropped as much (descriptive) (pre-registered, scored once 2026-12-09).**
   Caption-targeted A2 failed 79.8% vs released A0 87.4%: +7.7 points [0.0, 16.3], one-sided p 0.027. Holm across
   the two lanes tests Lane T's smaller p-value first at 0.025 (alpha/2; Lane P's p is 0.43), so H1 misses and no pre-registered hypothesis
   passes; H2 untested (A2 vs A3 -1.0 [-10.9, 6.9]). Generic A1 81.2% (+6.2 [1.0, 12.1]) and hazard-targeted A3
   78.8% (+8.6 [0.5, 19.0]) gained as much (descriptive, uncorrected): every fine-tuned version, at the same planned
   frame budget, failed less, so the caption groups are not shown to add anything over generic fine-tuning. 27 routes x 15 seeds, 405 drives per arm, none lost
   (`results/closed-loop/score-T.json`, `holm.json`).
   Secondary checks (`results/closed-loop/checks-T-fixed.json`): H3 (descriptive, 288 paired drives on 144 authored
   dev routes) +2.78 [-4.17, 9.72] points, one-sided p 0.234 (A0 60.4% vs A2 57.6% failing). H4 first read invalid
   (`checks-T.json`, -195.1; the Bench2Drive scenario runner used for TF++ logged a minimum-speed event above 100%, whose leaderboard factor pushed single route
   scores up to 33,296 on a 0-100 scale, `docs/WHAT_BROKE.md`, 2026-12-10); post hoc corrected H4 +1.88 [-1.83, 5.30], one-sided lower bound -1.18 >= -2,
   non-inferior on 59 of 60 Bench2Drive routes (118 pairs, none lost; correction in `adapters/simlingo/sweep_local.py`, commit `2c33d3f`).
7. **Lane P secondary checks (Chris, 2026-12-08 and 2026-12-10 rescore).** H3: retraining did not change failures on authored dev routes
   either (-0.35 points [-3.1, 2.4]). H4 first read (`checks-P.json`, 47 of 60 routes): -0.19 [-2.80, 2.40], lower bound -2.35 against margin -2,
   13 of 60 routes dropped, non-inferiority not shown. Post hoc rescore after restoring scenario files on 12 routes
   (`checks-P-fixed.json`, 59 of 60 routes, 118 pairs, only `b2d_23918` lost): H4 -1.39 [-3.81, 1.01], lower bound -3.42,
   non-inferiority still not shown.

8. **m23's level is high again on seeds 30 + 31, but not on every pool without seed 29 (H27b, own rule locked first, protocol 1027a01a, measured).** On
   seeds 30 + 31 its floor ratio is 2.18 (bar for `high` 1.7; 95% interval
   [1.14, 2.30], which the rule does not use), so the high fresh reading does not need seed 29. With groups fit once on all
   five seeds, m23 scores 2.11 on seeds 27 + 28 and 2.40 on 30 + 31, against 1.27 and 2.18 refit, so H27's low reading
   goes with the groups refit on that pool (descriptive; the five-seed fit includes the scored routes; the paired gap between
   the pairs is +0.92 [0.04, 1.25], post hoc). **One unit, PedestriansOnRoad, carries m23's level on
   every fresh pool that reads high, not only here** (post hoc, D45, `results/h21/unit-reliance/report.md`): without it m23 falls from
   2.18 to 1.20 on 30 + 31 (1.21 in the recount), from 2.78 to 1.50 on seeds 27 to 29, from 2.11 to 1.78 on the dev pool, and
   from 2.40 to between 1.26 and 1.58 on the test pool (bounds). The infraction log falls by at most about 0.27. H27 is the
   exception (1.27 to 1.35). The finalists were chosen partly on this unit. Exact PCA gives m23 the same groups and the
   same 2.18 (post hoc, `results/h21/h27b-pca-solver/report.md`). Its lead over
   B3-behaviour there includes 0 (+0.048 [-0.022, 0.110]), two-seed pools range from 1.27 to 2.79, and H27's own decision
   stays `no_conclusion` (`results/h27b/report.md`). 26 of the 400 routes were lost and none was rerun. H27b covers SimLingo
   only, on the search's own model and 100 route pairs, so it says nothing about other models (item 2 stands) or about
   whether the search inflated m23.
9. **A reader with only the paper and this repository can recompute 32 of the 193 numbers that the main part of the mock paper printed on 2026-12-30 about our own measurements** (D80, plan 97ed9dfc and its repair edae62c8 committed before any class, counted,
   `results/h21/d80-what-a-stranger-can-recompute/report.md`). Of the 169 on real drives it is 18. The count departs from its plan in two places (code audit r58): a strict count gives 24 of 193 and 12 of 169, and with both departures undone it is 30 and 12. Only three of the 18 need neither a stored list of groups nor stored totals by type. Another 77 of the 193 can be looked up in a committed output file, and 61 stand only in prose, 60 of them in the comparison table.
   In a random sample of 80 numbers from the appendices 43 can be recomputed. Scores on SimLingo's dev pool and on seeds 27 to 29 can be checked from the committed groups on, and so can most counts on made-up pools. No caption lead on a test pool or on H29's drives can, and no score on UniAD (item 1).
   So a referee who says that the paper cannot be checked from outside is right about most of it. This does not say that a number is wrong. The readers were models of one family, which also wrote much of this repository, so the counts may be too kind; this was not measured.
   One sentence of the paper differed from the public files: m23's ratio on one dev seed is 1.0 to 1.1 and not "about 1.0". One had no public source for UniAD: that every generalisation route of Wall fails. Both are repaired in the mock paper.

## Lessons and constraints
- **Commit the score file together with the table that quotes it (D80).** 61 of the 193 main numbers of the mock paper stand only in prose, and for at least 45 of them the public scripts name a stored score file that is not committed. Commit the names of drives without a result too: 34 missing names alone keep five main numbers from being recomputed.
- **Print how often a test finds a true lead beside how often it names a false winner (D74).** With separate groups for both rows our rule names a false winner in at most 29 of 1,000 tries when no list knows anything, where a fair rule does in about 50: its interval is then about 1.3 times as wide as the leads scatter. The same rule misses many planted true leads of 0.05, and it names a winner in up to 103 tries when both rows know the types equally well. The first number alone would have looked like a repair (post hoc, H28's drives).
- **Test the signal of a made-up rival before use, and give its answers from two versions (D78, D79).** D78's made-up list for behaviour had the stored group sizes, and its intervals were nearly as wide as the real ones, but it scored only about half as far above chance as the real list. A second list with the real signal passed seven tests that had not set it. The two give a price of about 400 failing pairs and none up to 1,600 (D82), and they find a true lead of 0.05 in 50% to 80% and in 32% to 46% of tries. The counts cannot say which one is nearer to a real list, because luck could have made the gap in signal between them (post hoc, made-up pools).
- Refit rows score higher against random groups on bigger pools (post hoc, measured, protocol 3f15a64,
  `results/h21/pool-size/report.md`: m23 median 1.51 on 10 draws at 34 pairs to 2.11 at 100; B3-infraction stays near 2). Compare ratios only at matched pool size.
- At two seeds per pair the rise is not general (post hoc, protocol efb2b82, measured,
  `results/h21/h27-pool-size/report.md`): from 34 to 100 pairs m23 rises +0.02 on fresh-seed H27 and +0.72, +0.19,
  +0.48 on the three two-seed H21b pools, so the locked rule reads "not seen at two seeds per pair". On 20 draws
  instead of 10, the three-seed rise in m23 falls to 0.35, under the 0.5 bar; query-mean still rises (+0.62, H27
  +0.59). H27's m23 is below every two-seed H21b pool at all four sizes (gap −0.015, −0.20, −0.31, −0.37), but the
  unsearched infraction log is also lower at 34 and 100 pairs, so the gap is m23-specific only at 50 and 67.
- The j40-j77 pools do not trail m23 because their own source pushes small route-L8 axes out of the top 10 (post
  hoc, protocol-first, measured; NOT SUPPORTED on top-10 and rank-averaged). Over the 35 source-first rows the
  top-10 deficit is +0.086 [-0.037, 0.219], nearly all PedestriansOnRoad. m23's 0.444 there comes from a 4-route
  axis of m15's own source, and no route-L8 axis scores above 0.068 on that unit. Putting route-L8 first recovers
  -0.003 (`results/h21/small-axis-displacement/report.md`).
- The whole-sequence img-mean (img-mean-allseq) does not show that rise (post hoc, measured: 1.79 at 34 pairs to 1.81
  at 100, +0.01; `results/h21/pool-size-img/report.md`); the tagged llm10 img-mean row is untested.
- Seed repeats (post hoc, protocol edc3999, `results/h21/seed-repeat-inflation/report.md`): on H21b every row,
  unfitted baselines included, groups seed copies of one pair more than random groups do, and the units are copies
  too (PedestriansOnRoad: 9 failing routes from 4 pairs). Merging copies leaves m23's score unchanged (0.190 to
  0.193) but raises the floor (0.090 to 0.134), cutting its ratio lead over B3-behaviour from 0.63 to 0.33; the
  locked rule reads "seed repeats carry part of it". At matched pool size removing repeats does not shrink the lead
  (0.38 one seed per pair, 0.37 with repeats kept; D33's control matched on failing routes gives 0.34, below), so the
  cut follows pool size, not copies. The H21b-to-H27 drop (two seeds) has no clear reading.
- Seed copies on the three-seed H27 pool (D33, post hoc, protocol 5cb35616, measured,
  `results/h21/h27-three-seed-seed-repeat/report.md`): on H21b and three-seed H27 alike, every row, the unfitted logs
  included, groups a route's seed copies above size-matched random axes (no random draw of 2,000 reached any row;
  "clear"; corrected 2026-12-20: this line also gave m23's place between the two logs as "clear", a reading the
  protocol calls descriptive and keeps out of this line).
  Counting copies once raises the floor 1.25 to 1.60 times and cuts m23's ratio by 0.53 to 0.98, and the floor carries
  the cut in every cell on both pools ("clear"; corrected 2026-12-20: this read 1.61, the report's Answer rounding of
  a stored 1.6047). m23's three-seed-minus-H21b gap keeps an interval that includes 0 in every collapsed cell (+0.36
  to +0.56, against +0.67 [−0.21, +1.38] at route level; "clear"). At a matched failing-route count, m23's lead over
  B3-behaviour in ratio units follows pool size on both pools (one seed per pair 0.38 and 0.57; whole pairs 0.34 and
  0.63; "clear"). The protocol admits only clear readings here.
- Metric, unit-weighting and unit-admission choices (post hoc, protocol cc8f97a, measured,
  `results/h21/metric-admission-sensitivity/report.md`):
  - 144 rescorings on H21b and the 120 defined on two-seed H27 reverse no ordering, but the locked rule reads "metric/admission
    sensitive". Edge separations come and go: query-mean above B3-behaviour on H21b survives in 7% of cells, and
    B3-infraction above B3-behaviour in 94% (H21b) and 75% (two-seed H27). With repeated scorings of one unit set
    merged, the shares are 10% (10 of 104), 91% (95 of 104) and 75% (42 of 56)
    (`results/h21/grid-shares-merged/counts.json`, review r37; added 2026-12-20 by review r38).
  - m23's H21b-to-two-seed-H27 drop keeps its sign in every one-factor cell ("drop robust"). It ranges from 0.19 to
    1.02 in floor ratio, and the matching score drop's interval includes 0 in all 120 cells.
  - Three-seed H27 (D32, post hoc, protocol 8cc7ebe2, measured, descriptive,
    `results/h21/h27-three-seed-metric-admission/report.md`): m23's point lead over B3-behaviour, its floor ratio at
    the held level and its positive gap over H21b hold in every cell that admits PedestriansOnRoad and all go when
    admission cuts the units to CustomObstacles alone (A2 to A4, one cell on this pool); "no row clears B3-behaviour"
    breaks in slices that keep PedestriansOnRoad (corrected 2026-12-20: this read "every reading holds while
    PedestriansOnRoad is admitted", which reading 2 does not).
    (1) m23 leads B3-behaviour at the point in all 72 A0 / A1 / A5 cells, but "fails in a slice" at A2 to A4 (−0.001,
    a near tie). (2) No row clears B3-behaviour at the base, but some row clears in 118 of 144 cells (B3-infraction
    113, m23 19, all under A5, query-mean 11, all weighted): "base not kept". With repeated scorings merged,
    B3-infraction clears in 49 of 80 distinct cells (61%, against 78.5% per cell; `grid-shares-merged/counts.json`).
    (3) m23's floor ratio stays at the held level under weighting (2.47, 2.60) and drops to 1.57, between the bars, at
    A2 to A4 ("below held level in some cells"); PedestriansOnRoad's share is "weakened" (0.36 to 0.64 in the slices
    that admit it; corrected 2026-12-20: this read 0.37, the report's rounding of a stored 0.3646). (4) m23's
    three-seed minus H21b gap includes 0 in every one-factor cell (A1 at the edge) but turns negative at A2 to A4
    (−0.24, −0.15): "not robust".
- Pair leverage (post hoc, protocol bee7d45, measured, `results/h21/pair-influence/report.md`): on H21b, m23's lead
  over B3-behaviour is carried by a few pairs (locked reading "few-pair", same under re-evaluated admission). This is
  a point lead on the six prereg units (0.190 against 0.133); its pair-bootstrap interval, +0.057 [−0.004, +0.135],
  already includes 0 (`results/h21/failure-type-null/report.md`, raw lead).
  Removing `f2d-86` (three seed copies of one PedestriansOnRoad scenario) takes 45% of the rank-averaged lead and 47%
  of the top-10 lead; the top 3 pairs take 67% and 79%; no single removal reverses it. m23's own score is spread out
  (`f2d-86` holds 15%), and an unfitted lead of similar size (B3-infraction over B3-behaviour) loses only 6-8% to its
  top pair. On two-seed H27 the reading is "mixed": the +0.008 lead reverses without `f2d-32`.
- Pair leverage with refitting (post hoc, protocol 0cc98d8, measured, `results/h21/pair-influence-refit/report.md`):
  on H21b the locked reading is "persists". Refit without `f2d-86`, m23 builds no new PedestriansOnRoad axis (best
  top-10 match 0.073, against 0.444), and the pair takes 49% and 65% of the lead (retention 1.09 and 1.36). Both
  labels are within refit noise, and the lead itself is not refit-stable. Dropping a pair with no failing route moves
  it by up to 0.064 and 0.097, mostly through B3-behaviour regrouping. 5 (rank-averaged) and 36 (top-10) single
  refit removals reverse it. Seed copies: each of the three copies acts the same; the reading is "copies together"
  with fixed axes and "mixed" with refit axes.
- Pair leverage on the three-seed H27 pool (D30, post hoc, descriptive, protocol 039ea994, measured,
  `results/h21/h27-pair-influence/report.md`): the locked reading is "spread" for both m23's lead over B3-behaviour
  and m23's floor ratio. The top 3 pairs move them by 0.032 and 0.053 (rank-averaged, top-10) and 0.24, all under
  their pair-bootstrap half-widths (0.099, 0.144, 0.81); re-evaluated admission gives the same labels.
  PedestriansOnRoad's pairs pull both ways: removing `f2d-86` lowers the ratio most (by 0.098) but barely moves the
  lead, and removing `f2d-85` raises both (lead +0.031 and +0.038, ratio +0.34) (corrected 2026-12-20: this read
  "(−0.098)" and "`f2d-85` raises both", against the report's sign, where influence +0.098 means the pair holds the
  ratio up). Removing all five of the unit's pairs together moves the ratio by more than its half-width (2.78 to
  1.48; lead +0.085 to −0.004; descriptive, outside the locked rule). The three-seed lead is less concentrated than
  H21b's (top pair 17-21% against `f2d-86`'s 45-47%).
- Unit and axis-size split of m23's lead (D36, post hoc, descriptive, protocol 05ab021b, measured,
  `results/h21/h27-three-seed-unit-size/report.md`): PedestriansOnRoad carries most of m23's rank-averaged lead over
  B3-behaviour on both pools (+0.090 of +0.085 on three-seed H27, +0.043 of +0.057 on H21b), and axes of 5 routes or
  fewer do not (shares −0.16 and 0.24; corrected 2026-12-20: this read −0.17, a second rounding of the report's
  −0.165 for a stored −0.1648). The locked answer is "differs: U_score": the unit is the majority of m23's
  own three-seed score (0.57) but only its largest unit on H21b (0.29). m23 has no axis of 5 routes or fewer on three
  seeds; there a 9-route m15-source axis carries the unit (0.655 of 0.663). On H21b the 4-route axis supplies 0.089 of
  the unit's rank-averaged 0.325 but all of its top-10 0.444, so "a 4-route axis carries PedestriansOnRoad" is a
  top-10 statement. At a 10-route cut small axes carry the lead on both pools (1.58, 2.10).
- Resampling unit (post hoc, protocol e678768, measured, `results/h21/resample-key/report.md`): the locked rule
  reads "key-sensitive".
  - Resampling the 25 scenario classes instead of the 100 pairs removes the only m23 separation: B3-infraction above
    m23 on two-seed H27 becomes −0.061 [−0.133, +0.010].
  - Resampling single routes makes m23 clear B3-behaviour on H21b (+0.057 [+0.007, +0.103]) and makes its
    H21b-to-two-seed-H27 drop clear 0 (0.837 [0.107, 1.229]). Seed copies fail together, so these intervals are too
    narrow.
  - Two ties (m23 against B3-infraction on H21b, m23 against B3-behaviour on two-seed H27) and most floor-ratio verdicts
    hold under all three units. The prereg pair key stands.
  - On the three-seed H27 pool (D31, post hoc, descriptive, protocol 9b69fe7b, measured,
    `results/h21/h27-three-seed-resample-key/report.md`) the rule again reads "key-sensitive": none of D27's 10
    pair-key row separations (5 rank-averaged, 5 top-10) survives resampling the 25 scenario classes, while every
    floor-ratio verdict holds under all three units (m23, m40 and both logs above the floor; m23 three seeds minus
    H21b +0.67, scenario key [−0.67, +1.44]; corrected 2026-12-20: this read −0.68, the report's second rounding of a
    stored −0.6748; m40's "above" uses the stored seed-0 axes, and under the pair key it holds in four of six PCA
    arms, D38 below).
    Row orderings on three seeds do not survive the scenario key. The route key keeps all 10 and adds 15, but its
    intervals are too narrow, so those are not evidence. The scenario key adds one marginal
    separation, query-mean above B3-behaviour (+0.059 [+0.002, +0.148], bootstrap median).
- Best-of-N null (post hoc, protocol 27c8cc5, measured, `results/h21/best-of-n-null/report.md`): the locked rule
  reads m23 "ordinary for a best-of-300", because although no size-matched random relabelling of m15's groups reaches
  its rank-averaged 0.288 (0 of 20,000 draws), Ward cuts on random projections of m15's own space reach it in 4.6% of
  single draws and their best of 300 has median 0.346; independent draws overstate the chance maximum for correlated
  tries, which leans this reading towards "ordinary".
- Size-matched relabelling null on H21b (D56, post hoc, descriptive, dev data, not evidence: H21b chose m23; not a
  significance test; protocol e9a2ef46, measured, `results/h21/d56-h21b-size-null/report.md`): with each row's groups,
  per-seed sizes and overlaps kept and failing members relabelled within seed (10,000 draws per row, routes fixed), m23, m40,
  j09 and both logs sit above every draw on the primary units (m23 0.190 against 0.094 [0.083, 0.114]), the five null medians
  lie within 0.006 of each other, and B3-behaviour sits inside its null on the reports' three units (0.116 against 0.106, 17%
  of draws at or above), so m23's dev lead over B3-behaviour is almost all margin (+0.053 of +0.057 primary; +0.239 of +0.242
  in the 0.395 against 0.152 named top-10 cell; points, no interval).
- Method-search synthesis after 325 tries (post hoc, descriptive, protocol 94f78db, tallies of committed JSON,
  `results/h21/method-search-synthesis-20261214/report.md`): the 52 tries since j71 (26 scored families) all keep m23's
  whole-route L8 axes (50 pool a new source with them; j193 and j194 only reorder m23's own ten axes), so all 52 hold
  Wall's 12-route axis and match m23's Wall top-10 (0.529). None has a point estimate above m23 on the rank-averaged
  score over the reports' three units; on the top-10 score j138 is above m23 at the point (0.432 against 0.395, +0.037
  [−0.001, +0.327], `results/h21/j138/report.md`), and tries before j71 were not tallied (corrected 2026-12-14: this
  sentence read "None has a point estimate above m23" without the metric). 46 are below m23's top-10 on
  PedestriansOnRoad, which holds a median 82% of each row's rank-averaged deficit.
  m23's score there rests on m15's 7- and 4-route groups, and the 4-route group is three seed copies of `f2d-86` plus
  one `f2d-88` route. Of the six rows that reach m23's 0.444 on that unit, five hold that group and j138
  holds its routes inside a 5-route group (0.556); all six were built on m15's own points or m23's own axes. With m23's ten axes fixed, the three orders tried score 0.217, 0.266 and 0.288 (m23's). No
  untried direction with a label-free reason to expect a different result was found; the one label-free change named,
  counting a pair's seed copies once, changes what is measured, and the report expects it to move the H21b score down,
  not up, since merging copies raised the chance floor from 0.090 to 0.134 (corrected 2026-12-19: this read "is
  expected to lower every score", more than the report says). Intervals against
  m23 reach a median 0.134 below the point, so only a lead of about 0.13 could show (an extrapolation). The report
  recommends, as a judgment and not a result, stopping the H21b-only search in its current form. Jerry stopped it on
  2026-12-14 and m23 stays frozen; it reopens only with units that count a pair's seed copies once, a changed
  template and a pool nobody has read (`docs/STATUS.md`, Current position; `docs/JOURNAL.md`, 2026-12-14 entry "The
  H21b method search is stopped").
- PCA solver (D38, post hoc, descriptive, protocol 4b95a595, measured,
  `results/h21/pca-solver-sensitivity/report.md`): m03's PCA is a seeded randomized approximation (code audit r32).
  Rebuilt under exact PCA and PCA seeds 1 to 4, m23, m40 and m15-source keep their prereg class on all three dev pools.
  m23's locked two-seed H27 ratio is 1.271 (stored, seed 0) or 1.252 (exact PCA), so the locked `no_conclusion` is
  solver-stable. One interval reading moves: m40's three-seed ratio interval clears 1 under four arms (exact PCA
  included) and includes 1 under seeds 2 and 3, so "m40 above the floor on three seeds" depends on the PCA seed.
  m15-source on two-seed H27 drops from 1.589 to 1.330 under exact PCA (paired difference −0.260 [−0.483, −0.004]);
  its class holds. The test pool, TF++ and UniAD axes were built the same way and are not checked.
- Test pool and TF++, local checks (D40, post hoc, descriptive, protocol f9993b4b, measured,
  `results/h21/test-pool-local-checks/report.md`): B3-infraction's "none" axis is empty on the SimLingo test pool
  (0 of 357 failing routes; the frozen code rebuilds the stored axes exactly). Exact PCA on the test pool and TF++,
  the short window on both, and the none axis on TF++ stay open: their inputs are not local. UniAD not looked at.
- Only UniAD is blind; SimLingo and TF++ outcomes were read before scoring. Say so next to every dev-model number.
- The best-size floor picks the size after seeing scores: it is generous, which makes "above floor" conservative and
  "below floor" lenient.
- This side cannot read Chris's scratch. Per-rollout closed-loop data arrive only through him.

## Open questions
- Does the interval rule name false winners with published methods on other public data? D81 tried one small data set with group makers written by us, and by its bar this is `not shown` (item 1). Review r73, step 10, asks for at least three published methods on several data sets. It needs a download and a machine, so it waits for Jerry.
- Which files may be released? Jerry and Chris decide (D80, item 9; the list is in `docs/STATUS.md`). UniAD's outcomes and groups would let a reader recompute 53 more main numbers, SimLingo's test pool 20 more after that and TF++'s 19 more. This is a judgement, because nobody had the files.
- Why is it not shown that targeted retraining helped: no effect on the targeted modes, or an effect hidden by layout collisions?
  Needs per-rollout Lane P records (asked on issue 9, 2026-12-07, comment 7503305962).
- Does the caption lead (item 1) hold on a fourth model (PlanT 2.0 discovery pool)? Dropped on 2026-12-07, because it waits for Chris's files. PlanT cannot be blind (Lane P read every
  route's outcome), but a type-blind caption-vs-behaviour read is possible at no GPU cost. It needs Chris to share
  Lane P's per-rollout outcomes, frames and caption groups (`docs/research/experiments/plant-fourth-model/plan.md`).
- Does targeting add anything over generic data on TF++? Needs an A2-vs-A1 interval, which the plan does not compute.
- Is the caption lead (item 1) smaller on fresh SimLingo drives, or only noisier? H28's interval allows no real change. A top-10 caption score on
  the three test pools would show whether the caption reading depends on the metric (review r50, concern 333); on H28's pool
  it does (D48, post hoc: only top-10 puts the lead above 0), and on H29's pool it does the other way round (the planned top-10 read, +0.100
  [-0.029, 0.234], includes 0). This needs the caption groups from Savio (D66, below).
- Does the caption lead differ between fresh TF++ drives (H29) and fresh SimLingo drives (H28)? No test compares the two models.
  Does it hold on fresh UniAD drives, or on routes outside the test pool? No such test has run.
- How much of the caption lead (item 1) on the three test pools rests on places in B3-behaviour's list that add almost nothing (near copies and
  one-route groups)? On H29's pool four of its ten places do. Without them the lead's interval includes 0 (`results/h29/rival_places.py`, post hoc), though only 0.014 of matched deals reach that lead.
  The stored SimLingo pools are done (D62, post hoc, `results/h21/d62-wasted-list-places/report.md`): one to four of its ten places do, and
  H28's caption lead without them is +0.007 [-0.029, 0.049]. The three test pools still need Chris's group files (D66, below).
- How often does the rule put a lead over B3-behaviour above 0 on the three test pools when there is no signal? It is not measured there, and item 1 rests on the same score,
  interval and rival. The rate changes with the pool: 69 of 600 tries on H28's three pools and 96 of 200 on H29's (random captions against B3-behaviour's list with its routes
  shuffled). With both real lists and random units it is 33 of 600 and 160 of 200 (post hoc, `results/h29/rehearsal-check/report.md`). `real_pool.py` in that folder would measure it, but it needs Chris's group files (D66, below).
  **A larger pool would not settle it by itself** (D67, made-up data only, `results/h21/d67-rule-by-pool-size/report.md`; all of it is post hoc, and its second run was planned with a critic's trial counts known; it is in the NeurIPS mock paper). With eight times the routes and no link in either list, the rule names a winner in 0% to 99.5% of 600 tries, where 5% are due: `it depends on the lists`. It falls to what is due or below with
  one wasted place and lists that follow routes for 7 types and for 2, and it stays at 57% for H29's shape. A list without wasted places helps in most cells but at the real size leaves 13% to 33% at H29's shape and at UniAD's failure level. With eight times the routes as well, five of its six cells are below 5% and the sixth is 89%, for the rival. A second recount of 36 cells agrees. Two effects of list shape explain the false winners: a chance level that is not 0, and an interval that lies above the lead. These are rates of
  made-up lists. Made-up pools of H29's shape are harsher than its real drives, and on H29's real lists D65's estimate falls with more pairs (62%, 29%, 14%). So no number of D67 may stand for the rate on a real pool.
- Which interval could show that two methods are equally good, and what would it cost? On made-up pools (post hoc, D76, item 1) the interval of this study holds the true lead between two methods too seldom at every size from 20 to 400 failing pairs. An interval as wide as the leads truly scatter would need at least 320 pairs there, but no real study can compute it. A repair that a real study can use, for example more groupings a method, was not run,
  and neither was a count for two given lists. On pools that scatter as widely as H28's the price of a clean answer with ten types is 320 pairs for two rows in the captions' form and 560 for two trees cut once, if both lists name 60% of the pairs' types (D77, item 1). For captions against such a tree it is 560 to 800, if the tree names 60% and "no lead" means equal mean scores (D78 and D79, item 1). Against nested groups, as printed, it is open: about 400 with D78's made-up list, and with D79's no size up to 1,600 was enough (D82, post hoc, `results/h21/d82-price-above-800/report.md`). The clean tries hardly move from 1,200 to 1,600 pairs (776 to 794 and 775 to 791 of 1,000, where 800 are asked), and the made-up leads scatter as widely at 1,600 as at 200. Larger sizes were not run. The largest of our six tests whose number of failing pairs is public has 40.
  A part of the rule's false names on made-up pools comes from choosing the best groups anew in every draw of the interval (D79); what makes the rest is open too.
- How often do random units reach the caption lead on the three test pools? H28's primary pool and H29's drives are done (D63, post hoc): 47% of matched deals, and a share of 0.0005 over every one. The test pools, which carry item 1, are not. The commands, the
  files and the reading rule, fixed before any test pool is read, are at the end of `results/h21/d63-dealt-units-null/report.md`. It needs Chris's group files. It would also show whether B3-behaviour's list follows failure types
  there: on H28's pools it does, and on H29's drives no link shows. D66 (below) replaces those commands with one.
- Do captions win only because the describer names the inserted object that defines each failure type? Still open. D64 (post hoc, item 1) is the one check of it. On SimLingo the descriptions follow the types without the words for things and vehicles, but captions are not shown to win there. On TF++, where they do win, the
  test cannot tell, and the lead of groups made from the words is not shown once those words are cut. Groups made from those words alone do about as well as the full text on both. On SimLingo's 21 pairs whose base twins (the same routes without the inserted object) fail too, the twins' words for things do about as well
  as the pairs' own. So the good score of those words alone does not show that the inserted object's name does it (code audit r57). A firmer answer needs new descriptions that leave the object out (D65, next item), or the same test on the three test pools, whose descriptions are with
  Chris. A plan for the test pools should fix four things before its first number (code audit r57; in full at the end of `results/h21/d64-object-words/report.md`): the margin as a median over 20 sets of random starts and not two, the twin's description in the place of the pair's own,
  the likeness without couples of pairs whose base routes name one scenario, with the number of units that still have couples, and a second deal within one scenario, read only if at least 10 pairs can move. Dealing the pairs into random units does not test it, because the pairs of one type hold the same kind of object. About two thirds of H29's group names match a type word (`results/h29/report.md`).
- Do captions still win when the describer may not name any object? A draft plan exists (D65, `docs/research/experiments/d65-object-blind-captions/protocol.md`), and no description was made for it. Its author and its second reader both advise not to run it. Only one of its three words, `lead holds`, could change a sentence in the body of the
  paper. And H29's 16 failing pairs give it little power: if half of the lead were left without names, one set of new descriptions would show it in 16% to 75% of tries, and the plan's own later steps bring that to about 2% to 51% (an estimate from stored lists, and partly guessed). It would need Jerry's yes.
- Is D60's interval for d, the gap between two methods' margins over random groups of their own shape, too narrow? Not on rows made by swapping the two methods' groups
  pair by pair, where the true d is 0 (D61, post hoc, `results/h21/d61-d-interval-coverage/report.md`; recounted by code audit r55): it holds 0 in 0.9775 to 1.0000 of 400
  simulated pools in all 16 cells. Coverage at another true d is not measured, and H27's stored interval against B3-behaviour is unlike the simulated ones,
  mostly because of a group of one route that the swaps break up.
- Does breaking ties in caption group size by name move the caption row on the three test pools? On H28 the reverse order
  takes the lead from +0.021 to +0.016 and changes no word (code audit r37, post hoc). This also needs the test pools' groups from Savio (D66, next item).
- **D66 is a plan and one command for the five questions above that need Chris's group files** (`docs/research/experiments/d66-test-pool-checks/protocol.md`, `results/h21/d66-test-pool-checks/run.py`): random units, the rule's rate
  without a signal, the places that add almost nothing, ties, and the top-10 score. It has not been run on any test pool, and only Chris can run it or share the files. What each answer changes in the mock paper is written down before
  any of them is known. On UniAD the random-unit check may give no reading, because its two types have only five route pairs each. D66 needs no descriptions, so it says nothing about the inserted object's name (D64).
