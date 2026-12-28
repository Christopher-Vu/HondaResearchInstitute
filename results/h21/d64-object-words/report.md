# D64: do the descriptions follow the failure types without the words for the object? (report)

**Post hoc and descriptive.** The words for things and vehicles were cut from the stored descriptions of H28 (SimLingo) and H29 (TransFuser++), the rest was sorted into ten groups by one fixed rule, and those groups were scored like the caption row. Points 1 to 4 are about SimLingo, point 5 is about TransFuser++.

1. **On SimLingo yes: the object's name is not the only link.** On H28's primary pool (seeds 27 to 31) groups made from the rest still follow the failure types: they score 0.137, against 0.102 on average with dealt types, and none of 10,000 deals reaches their score.
2. **But the object's words matter more than other words.** Without them the margin over dealt types falls from 0.050 to 0.035. Only 3 of 1,000 random cuts that remove as much text cost that much. The plan's word is **`both`**, and a second set of descriptions gives the same word.
   The fall from 0.050 to 0.035 is one set of random starts. With 20 other sets of random starts the rest keeps about half of the full text's margin (code audit r57).
3. **The listed words are also enough on their own.** They name any thing or vehicle, not only the unseen object. They are 14 of 87 words per description, and groups made from them alone score as well as groups made from the whole text (margin 0.049 against 0.050).
4. **The rest need not be about the failure.** It may be the road, the traffic, or a trace of the object that the word list misses. A trace is not needed for the link, as far as words can show it: the second reader also cut every word that is more
   frequent when the object is there, and the groups still follow the types (section 3). A list that uses no words at all, B3-behaviour, has a margin of 0.047. Descriptions of the same routes *without* the object are also alike within a type (share 0.010, 21 pairs).
5. **On TransFuser++ this test cannot say.** The plan's command read H29's drives once, after everything above was public. The plan's word there is **`cannot tell`**, because the two sets of K-means seeds disagree. The word for the lead is **`lead not shown without them`**: groups made from the full text lead
   B3-behaviour by +0.075 [0.030, 0.123] (matched share 0.001), and groups made without the object's words by +0.026 [0.001, 0.059] (share 0.119, where the plan asks for 0.05 or less). Groups made from the object's words alone lead by +0.083 [0.031, 0.139] ("H29's private drives", below).
6. **So the study may not say that captions win by understanding the failure rather than by naming the object.** Where the link is shown without the object's words (H28's primary pool), the captions' lead is not shown. Where the captions do lead (H29), the link is not settled and the lead is not shown
   once those words are cut. Not shown is not absent. The two words differ, so the plan gives each with its model and makes no general claim, and no test compares the models.

**The smaller SimLingo pools are less clear.** On seeds 30 and 31 the rest follows the types in every read. On seeds 27 to 29 it is not shown to with the first descriptions (share 0.127) and it does with the second (0.033). On seeds 30 and 31, where the captions' lead is above 0, these word groups do not show it even
with the full text, so the word there is `lead cannot be read`.

A second reader recounted the SimLingo part with a program of their own (`second_read.py`) and corrected this report. The changes are listed under Departures. No word and no value in `results.json` changed.
The same program then recounted H29's run (`h29-second-read.txt`, 51323872, measured) and gives both words and 28 of 30 lines again (the other two are the rest by clause), but it shows that neither word is firm: 20 other sets of six K-means seeds give
`cannot tell` 12 times and `lead not shown without them` 15 times, and `lead without the object words` in the other 5.

**No locked word changes:** H28 stays `not_shown`, H29 stays `replicates`, and m23 stays frozen. Nothing is chosen. These groups are a tool to look at a fixed row and enter no comparison table. No correction is made for the number of values looked at.

Protocol `docs/research/experiments/d64-object-words/protocol.md` (46c6a3e9, corrected by a critic in 56bcea3d, 07:50 PST on 2026-12-28), committed before any code or score. Runner, tests and the private command followed (e7c7796f, 08:01), then the
output (45a5c2ed, 08:16). All numbers are measured on 2026-12-28, from `results.json`, unless a source is named.

**Words.** A **unit** is a failure type that counts. A **pair** is a route with the unseen object and the same route without it, its **base twin**. To **deal** is to hand the failing pairs out to the units again at random; only pairs with equally many failing drives trade
places (D63's matched deal). A list's **margin** is its score minus its mean score over 10,000 deals, and its **share** is (deals that score at least as high, plus 1) over 10,001. A list **follows the types** if its share is 0.05 or less.
**The object's words**, or object words, are in this report the listed words that the cut takes: the names of any thing or vehicle, with up to two words before each. They are not only the name of the unseen object.

## 1. The deciding pool

Seeds 27 to 31: 963 routes, 315 failing, 7 units, 40 failing pairs behind them. Locked score, K-means seeds 0 to 5. The interval is over 2,000 draws of pairs.

| Text | Words per text | Score | Dealt mean | Margin | Share | Minus full text | Second descriptions: margin, share | Minus full text |
|---|---:|---:|---:|---:|---:|---|---|---|
| *Caption row, as stored* | | 0.167 | 0.119 | +0.048 | 0.0001 | | +0.054, 0.0001 | |
| *B3-behaviour, as stored* | | 0.147 | 0.099 | +0.047 | 0.0001 | | the same list | |
| Full text | 87.3 | 0.158 | 0.108 | +0.050 | 0.0001 | | +0.043, 0.0001 | |
| Object words alone | 14.0 | 0.155 | 0.106 | +0.049 | 0.0001 | -0.002 [-0.020, 0.016] | +0.055, 0.0001 | +0.015 [-0.014, 0.030] |
| **Rest** | 73.3 | 0.137 | 0.102 | **+0.035** | **0.0001** | -0.021 [-0.052, -0.0001] | +0.026, 0.0002 | -0.022 [-0.046, -0.006] |
| Rest with traffic (vehicles stay in) | 81.4 | 0.124 | 0.101 | +0.022 | 0.0007 | -0.034 [-0.052, -0.014] | +0.026, 0.0003 | -0.027 [-0.053, -0.014] |
| Rest by clause (whole stretches go; hangs on rounding, see below) | 23.2 | 0.091 | 0.087 | +0.005 | 0.106 | -0.067 [-0.097, -0.040] | +0.013, 0.0016 | -0.058 [-0.092, -0.042] |

- **The plan's sentence for `both`:** groups made without the words for things and vehicles show a link to the failure types, and losing those words costs more than losing as much other text.
- **The tool is close enough to the caption row.** The full text follows the types, and its margin is more than half of the row's (the plan's anchor). Full text minus caption row is -0.010 [-0.027, 0.020]. The two sort the drives alike to 0.52 (adjusted Rand index, 1 is
  the same sorting), and the row's own six runs agree to 0.76.
- **The cost of the cut.** Random cuts take words that are not listed until as much text weight is gone (0.248 of it, the real cut 0.247). Their mean margin is +0.054, and 3 of 1,000 are at or below the rest's (cut share 0.004). With the second descriptions none is.
- **Whether the fall holds for other pairs is on the edge.** The stored interval of rest minus full text ends at -0.0001. In 3 of 4 other random streams it ends just above 0, at +0.0006 to +0.0015 (`recount.txt`). With K-means seeds 6 to 11
  (-0.030 [-0.047, -0.005]) and with the second descriptions it stays below 0 in every stream. With 10,000 other draws in place of 2,000 it is [-0.053, 0.0005] (`second-read.txt`), so for the first descriptions and seeds 0 to 5 **the fall is not
  safely shown for other pairs**. The word does not use this interval.
- **Differences of about 0.01 say nothing.** Other K-means seeds alone move the full text's margin from 0.050 to 0.059. The rest *with* traffic holds more words than the rest, and its margin is smaller with seeds 0 to 5 (0.022 against 0.035) but not with seeds 6 to 11 (0.031 against 0.030).
- **The rest by clause cannot be read with the first descriptions.** The stored share is 0.106. But a change of the weights by 1e-15 of their size, which is rounding error, gives other groups for this short text: over 20 such changes the share runs from 0.017 to 0.216
  and is at 0.05 or less 5 times (with K-means seeds 6 to 11, 9 times). With the second descriptions it follows the types in 39 of 40. So there the link does not hang on words that stand beside the object. The cause was not pinned down; 9 of the 315 texts are empty, which makes
  exact ties. The other four texts give the same groups in all 20, on every pool (`second-read-rounding.txt`). No word of the plan uses this text.

## 2. All pools

Margin and share for each text. The last two columns: the cut share, and how often a link about half as strong as the full text's is found.

| Seeds | Descriptions | K-means seeds | Word | Full text | Object words | Rest | Rest with traffic | Rest by clause | Cut share | Half found |
|---|---|---|---|---|---|---|---|---|---:|---:|
| **27 to 31** | first | 0 to 5 | **`both`** | +0.050, 0.0001 | +0.049, 0.0001 | +0.035, 0.0001 | +0.022, 0.0007 | +0.005, 0.106 | 0.0040 | 82% |
| 27 to 31 | first | 6 to 11 | `both` | +0.059, 0.0001 | +0.055, 0.0001 | +0.030, 0.0003 | +0.031, 0.0001 | +0.005, 0.130 | 0.0010 | 86% |
| 27 to 31 | second | 0 to 5 | `both` | +0.043, 0.0001 | +0.055, 0.0001 | +0.026, 0.0002 | +0.026, 0.0003 | +0.013, 0.0016 | 0.0010 | 78% |
| 27 to 31 | second | 6 to 11 | `both` | +0.051, 0.0001 | +0.059, 0.0001 | +0.024, 0.0004 | +0.026, 0.0001 | +0.012, 0.0032 | 0.0010 | 86% |
| 27 to 29 | first | 0 to 5 | `cannot tell` | +0.047, 0.0003 | +0.064, 0.0001 | +0.009, 0.127 | +0.011, 0.088 | +0.008, 0.068 | 0.0010 | 60% |
| 27 to 29 | first | 6 to 11 | `cannot tell` | +0.042, 0.0003 | +0.054, 0.0002 | +0.005, 0.220 | +0.005, 0.246 | +0.001, 0.416 | 0.0010 | 50% |
| 27 to 29 | second | 0 to 5 | `both` | +0.039, 0.0001 | +0.057, 0.0001 | +0.015, 0.033 | +0.017, 0.020 | +0.020, 0.0052 | 0.0010 | 59% |
| 27 to 29 | second | 6 to 11 | `both` | +0.036, 0.0010 | +0.069, 0.0001 | +0.023, 0.0065 | +0.023, 0.0024 | +0.018, 0.0038 | 0.0010 | 46% |
| 30 and 31 | first | 0 to 5 | `rest follows` | +0.062, 0.0001 | +0.062, 0.0001 | +0.053, 0.0001 | +0.061, 0.0001 | +0.007, 0.121 | 0.180 | 70% |
| 30 and 31 | first | 6 to 11 | `both` | +0.080, 0.0001 | +0.060, 0.0001 | +0.032, 0.0005 | +0.043, 0.0001 | +0.016, 0.018 | 0.0010 | 77% |
| 30 and 31 | second | 0 to 5 | `both` | +0.071, 0.0001 | +0.084, 0.0001 | +0.036, 0.0004 | +0.045, 0.0001 | +0.005, 0.211 | 0.0010 | 79% |
| 30 and 31 | second | 6 to 11 | `both` | +0.075, 0.0001 | +0.086, 0.0001 | +0.031, 0.0009 | +0.034, 0.0001 | +0.013, 0.026 | 0.0010 | 79% |

- **Words by the plan:** `both` on 27 to 31 with either set of descriptions. On 27 to 29 `cannot tell` with the first descriptions, because a half-strength link would often be missed there, and `both` with the second. On 30 and 31 `cannot tell` with the first,
  because the two sets of K-means seeds give different words, and `both` with the second.
- **The fall from the full text to the rest is not shown for other pairs** (the plan's fixed addition) on seeds 27 to 29 with the second descriptions (-0.024 [-0.049, 0.005]) and on seeds 30 and 31 with either set (-0.013 [-0.045, 0.012] and -0.028 [-0.053, 0.010]), K-means seeds 0 to 5.
- **The last two pools add up to the first.** They are not further results, and they decide nothing.
- **The column "Rest by clause" hangs on rounding** in all 12 rows: from the same texts the lowest and the highest share of 20 differ by a factor of 3 to 280, and in 9 rows they lie on both sides of 0.05.
- **Top-10,** the best match in any order, gives the same picture on seeds 27 to 31: margins +0.127 for the full text, +0.156 for the object words and +0.075 for the rest (share 0.0001 each).

## 3. Is it the road, or a trace of the object?

A read without groups: how alike are the rests of two failing pairs of one type (mean cosine of the word weights), beside dealt types? For base twins the describer never saw the unseen object, so a link there is no trace of it.

| Seeds | Descriptions | Drives with the object: likeness, dealt mean, share | Base twins: likeness, dealt mean, share | Pairs in the units whose two routes both fail |
|---|---|---|---|---:|
| **27 to 31** | first | 0.255, 0.226, 0.0001 | 0.250, 0.226, **0.010** | 21 |
| 27 to 31 | second | 0.249, 0.223, 0.0001 | 0.264, 0.229, 0.0040 | 21 |
| 27 to 29 | first | 0.257, 0.235, 0.0008 | 0.238, 0.249, 0.739 | 12 |
| 27 to 29 | second | 0.254, 0.232, 0.0011 | 0.261, 0.261, 0.459 | 12 |
| 30 and 31 | first | 0.277, 0.249, 0.0002 | 0.278, 0.245, 0.048 | 13 |
| 30 and 31 | second | 0.281, 0.252, 0.0002 | 0.296, 0.268, 0.086 | 13 |

- **On the deciding pool,** in the plan's words: descriptions of the same routes without the object are also alike within a type. So the road, the traffic or what the car did there can make such a link without a trace of the object. This shows that they *can*, and not that they make all of the rest's link.
- **Does the twins' likeness need a shared road? (code audit r57, post hoc; a couple is two failing pairs of one type.)** Its 41 couples come from four of the seven types. Without couples whose base routes name one scenario it is still there (share 0.027 and 0.0037, for the first and the second descriptions; three types). Without couples whose routes with the object name
  one it is not shown (0.45 and 0.22), but only two types then have couples left. The likeness of the drives with the object, over all 40 pairs, holds both times (0.0001), from all seven types in the first case and four in the second. "Road" means here what the route files name; two roads with other names can still look alike.
- **Is a trace of the object needed? No sign of it (second reader, added after the result, seeds 27 to 31).** Some words that the list leaves in are far more frequent when the object is there. So the second reader cut those too, by one rule that knows no types: every stem that stands in
  a larger share of the drives with the object than of the base-twin drives, however small the difference. That takes 364 of the rest's 659 stems and 0.47 of its weight. The groups still follow the types with both sets of descriptions and both sets of K-means seeds: margins +0.012 to +0.032, shares 0.0001 to
  0.0120. With only the clearly more frequent stems cut, the shares are 0.0001 to 0.0005. **Two limits.** With the second descriptions the wide cut costs more than nearly all random cuts of equal weight (6 and 1 of 200 are as low), so there such words carry part of the link. And a trace in words
  that are as frequent without the object would stay (`second-read-attack.txt`).
- **The road is a likely part of it.** Pairs of one type share the base scenario in 35% of cases, against 2% for other pairs, over all 100 pairs (code audit r56, measured), and in 23% against 4% over the 40 failing pairs in units (code audit r57, measured). That is not a leak. It belongs to the rest.
- **The twin read is thin.** It rests on 21 pairs, and on seeds 27 to 29 it shows nothing.
- **On seeds 27 to 29** the rests are alike within a type (0.0008) although ten groups do not pick it up with the first descriptions. So finding nothing with groups there does not mean that nothing is there.
- **A yes was half known,** as the plan says: what the car did follows the types with no words at all (B3-behaviour's margin, 0.047), and the rest's 0.035 is below that.

## 4. The lead over B3-behaviour

Lead with its interval, then its matched share. K-means seeds 0 to 5.

| Seeds | Descriptions | Caption row, as stored | Full text | Object words | Rest |
|---|---|---|---|---|---|
| 27 to 31 | first | +0.021 [-0.027, 0.062], 0.466 | +0.011 [-0.023, 0.055], 0.403 | +0.009 [-0.027, 0.052], 0.434 | -0.010 [-0.057, 0.029], 0.886 |
| 27 to 31 | second | +0.023 [-0.014, 0.067], 0.261 | +0.005 [-0.029, 0.055], 0.672 | +0.020 [-0.018, 0.058], 0.253 | -0.018 [-0.052, 0.028], 0.983 |
| 27 to 29 | first | +0.051 [-0.061, 0.121], 0.100 | +0.022 [-0.078, 0.089], 0.347 | +0.038 [-0.079, 0.091], 0.044 | -0.018 [-0.121, 0.060], 0.980 |
| 27 to 29 | second | +0.045 [-0.067, 0.112], 0.125 | 0.000 [-0.105, 0.064], 0.596 | +0.026 [-0.097, 0.080], 0.100 | -0.024 [-0.131, 0.045], 0.972 |
| 30 and 31 | first | +0.056 [0.013, 0.111], 0.0020 | +0.017 [-0.019, 0.069], 0.331 | +0.006 [-0.017, 0.057], 0.318 | +0.004 [-0.033, 0.053], 0.655 |
| 30 and 31 | second | +0.046 [0.002, 0.101], 0.0080 | +0.020 [-0.020, 0.067], 0.094 | +0.039 [0.012, 0.096], 0.0098 | -0.008 [-0.042, 0.044], 0.962 |

- **By the plan the lead is read only if the full text's lead is shown,** by its interval and its share. It is not on any pool, so the word is `lead cannot be read`. On seeds 30 and 31 the word groups lose most of the caption row's lead even with every word in place.
- **The object words alone lead behaviour once,** on seeds 30 and 31 with the second descriptions (+0.039 [0.012, 0.096]). With the first descriptions they do not (+0.006). It decides nothing.
- **The rest is never shown to lead behaviour** (seeds 0 to 5: -0.024 to +0.004, every interval includes 0). Neither is the rest with traffic (-0.023 to +0.017), nor the rest by clause (-0.064 to -0.027). This is no evidence that the captions' lead comes from the object, because the full text does not show the lead either.

## Checks

| Check | Result |
|---|---|
| D62's gate on the three pools | 135 committed values each time, largest difference 5.6e-17 |
| D63's stored matched shares of the caption lead | 0.4657, 0.0999 and 0.0020 come back exactly; so do those of the second descriptions |
| This file's faster scorer against D63's, both stored rows, all 10,000 deals | within 5.6e-17; every new list also against `score_views.py` on the real units |
| The descriptions are the ones that the caption row sorted | yes, all six sets |
| The cut: taken and kept words make up the text, no listed word is left, random cuts take enough weight and no listed word | passes; the plan's word counts, its 9 empty texts and its new-word shares (1.7%, 2.6%) come back (tests) |
| A second process gives the same groups | yes, all six; also with 1 and 3 threads in place of 2 |
| The anchor | holds in all 12 reads. The full text's margin is 0.62 to 1.23 of the caption row's |
| Deals as the truth, at most 7% may get a share of 0.05 or less | 4.0% to 5.5%. This tests the code only |
| Half strength, needed only for `object only` | 82% on the deciding pool. The tries' mean margin is +0.023, 45% of the full text's |
| The road is visible in the rest's groups | yes: a drive and its base twin share a group in 23% to 33% of cases, 11% to 12% when shuffled |
| K-means seeds 6 to 11 give the same word | yes, except on seeds 30 and 31 with the first descriptions |
| The second descriptions give the same word | yes on the deciding pool |
| `recount.py`: same author, nothing imported from the repository, own deals and draws | every score and likeness within 5.6e-17, every share on the same side of 0.05; 2 and 0 of 300 own random cuts at or below the rest's |
| **The second reader's own program** (`second_read.py`, nothing imported from the repository; own word rule, text weights, scorer, deals, draws, random cuts and likeness) | on the plan's random streams every score, margin, share, interval, cut share, likeness and word is equal within 1.7e-16, on all pools, apart from the rest by clause. With 100,000 other deals no share changes its side of 0.05; 5 of 1,000 other random cuts are at or below the rest's |
| The same texts with weights changed by 1e-15 of their size, 20 times (second reader) | four texts: the same result every time. **The rest by clause fails:** other groups, and in 9 of 12 rows shares on both sides of 0.05 |

## H29's private drives

Added on 2026-12-28 after the run. The main session ran the plan's command **once**, from 09:07 to 09:11 PST, after the plan, the runner and the H28 results above were public (1cdea787). Its output is `h29.txt` (36bfdda1), totals only. All numbers in this section are measured and come from that file, unless the recount is named.
H29 is 1,194 drives of TransFuser++ on seeds 113 to 118, with 340 failing, 5 units and 16 failing pairs behind them. Its locked caption lead over B3-behaviour is +0.093 [0.035, 0.146].

| Text | Margin, share (seeds 0 to 5) | Lead over B3-behaviour, share (seeds 0 to 5) | Margin, share (seeds 6 to 11) | Lead over B3-behaviour, share (seeds 6 to 11) |
|---|---|---|---|---|
| *Caption row, as stored* | +0.047, 0.001 or less | +0.093 [0.035, 0.146], 0.001 or less | the same list | |
| *B3-behaviour, as stored* | -0.006, 0.726 | | the same list | |
| Full text | +0.033, 0.001 or less | +0.075 [0.030, 0.123], 0.001 | +0.023, 0.001 or less | +0.062 [0.020, 0.116], 0.003 |
| Object words alone | +0.039, 0.001 or less | +0.083 [0.031, 0.139], 0.001 or less | +0.034, 0.001 or less | +0.073 [0.028, 0.130], 0.001 or less |
| **Rest** | +0.006, **0.117** | +0.026 [0.001, 0.059], **0.119** | +0.015, 0.001 or less | +0.034 [-0.000, 0.066], 0.002 |
| Rest with traffic | +0.009, 0.048 | +0.025 [-0.005, 0.065], 0.068 | +0.008, 0.032 | +0.024 [-0.009, 0.059], 0.060 |
| Rest by clause (hangs on rounding, as on H28, so not to be quoted; no word uses it) | +0.005, 0.056 | +0.002 [-0.030, 0.038], 0.123 | +0.003, 0.204 | -0.002 [-0.032, 0.030], 0.157 |

- **The word is `cannot tell`: this test cannot say.** K-means seeds 0 to 5 give `vehicles or traffic`: the rest does not follow the types, and the rest with traffic does, just (0.048 against the limit of 0.05). Seeds 6 to 11 give `cannot tell`, because the anchor fails: the full text's margin, +0.023, is just
  under half of the caption row's +0.047. That near miss does not decide the word. Had the anchor held, those seeds would have given `both` (the rest's share is 0.001 or less and its cut share 0.005), and the two sets would still disagree.
- **The word for the lead is `lead not shown without them`.** The plan asks for an interval above 0 and a matched share of 0.05 or less. The full text's groups meet both. The rest's meet only the first with seeds 0 to 5, which decide. With seeds 6 to 11 they meet only the second and miss the first by a hair (-0.000), so the word would be the same there.
  That miss is not firm: with seeds 6 to 11, 12 of 20 other sets of deals and pair draws give `lead without the object words` (recount). With seeds 0 to 5 none does. So this word is no evidence that the lead comes from the object's words.
- **The object's words alone are enough for a lead.** Groups made from them do about as well as groups made from the full text (score +0.008 [-0.030, 0.045] and +0.011 [-0.014, 0.034] above it).
- **Losing those words costs more than losing as much other text,** as on H28: cut share 0.001 and 0.005. The fall from the full text to the rest is -0.050 [-0.082, -0.013] with seeds 0 to 5 and -0.028 [-0.073, -0.000] with seeds 6 to 11.
- **Not shown is not absent.** H29 has 16 failing pairs behind its units, H28's primary pool 40. A link about half as strong as the full text's would be found in only 64.7% and 59.1% of tries.
- **One read without groups points to a link in the rest.** Two failing pairs of one type have rests that are more alike than dealt types give (share 0.030). By the plan this is a read of the descriptions, and not of the caption row or of any groups. The same read for the base twins
  was not made, by the plan's rule for too few pairs. So nothing here tells the road from a trace of the object.
- **B3-behaviour is not shown to follow the types here** (share 0.726), as D63 had found. So the captions lead a weak rival on these drives.
- **The other checks pass:** the known check line is equal, a second process gives the same groups, the deals that stand in for the truth pass, the road is visible in the rest's groups, and 0.8% of the content words are new, where more than 5% would have changed a yes into `cannot tell`.
- **These word groups are not the caption row.** The full text's lists and the caption row's are alike to 0.47 and 0.50, and the caption row's own runs to 0.93. If the first is under half of the second, the plan lets the report speak of the descriptions only. The rounded output cannot settle that for 0.47, so
  this section speaks of groups made from the descriptions.

**How it was tested before.** The command ran on H28's pools of seeds 27 to 31 and of seeds 30 and 31, laid out like H29's folder. It gave the same scores and words as the main run, with other random streams, in 4 and 2 minutes. If the pool does not give H29's known line, or a second process gives other groups,
it stops without a D64 number. Tests run it on made-up drives with marked types, routes, group names and words, to the end and into four crashes, and look for the marks. The second reader ran it on seeds 30 and 31 too. The recount later read the same private files with its own program, and its totals alone are public. The command:

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src; D=~/autoresearch-local/data/results/h29
/opt/miniconda3/bin/python results/h21/d64-object-words/run.py --pool $D/pool/manifest.json $D/pool/routes.jsonl --texts $D/a1/h29/groups.json \
  --mapping $D/pool/mapping.json --caption $D/a1/axes.json --rival $D/pool/b3_behaviour.json --known-words ~/autoresearch-local/data/results/h28-captions
```

## Guesses against results

- **Right:** the anchor holds (70%); `both` was the likeliest word for the author (40%) and for the critic (35%); the second descriptions give the same word (65%); the twin likeness is at 0.05 or less (55%).
- **The rest by clause follows the types** had 35%. With the first descriptions this cannot be read (rounding), and with the second it does.
- **Wrong:** H29 gets the same word as H28 (45%). It is `cannot tell` there and `both` on H28.

## Choices that the plan left open

All were in the committed code before any score existed.

- The three fields of a description are joined with a punctuation mark between them. In the lenient cut a word that is never taken is passed over, and the word before it is still looked at. Both readings give the plan's own word counts.
- Words that a random cut may take: content words whose stem is neither listed nor shared with a function word.
- In a half-strength try the random half of the pairs is dealt by the matched deal too. 29% of the pairs then change their unit on the deciding pool.
- For the road check the six runs are shuffled together. The adjusted Rand index uses the drives that both runs place.

## Departures from the protocol

- **Two starts gave nothing.** At 07:59 PST the commit of the code failed, and the same command line then tried to start the run. It failed before Python began, so the code was committed first after all (08:01). The next start stopped in the laptop's sandbox before it read a
  description. The output is from the third start, on the committed code.
- **Three processes and not two:** one that waits and two that work, for 573 seconds.
- **The second process repeats** the groups of all five texts, both sets of K-means seeds and the first ten random cuts, and not all 1,000 cuts.
- **Corrected by the second reader:** the first sentence answered another question than the title; "scores lower" stood beside margins; "never leads" stood beside +0.004; the plan's sentence on the fall was missing for the smaller pools; the clause text was read as if its groups could be
  repeated; and the cut of the object's traces is new. No code and no stored number changed.
- **Added after the output:** `recount.py`, and one change to the private command (3a428f2b). It printed the two likeness values beside their shares. The plan allows the shares only. No stored number changed.
- **Added at the landing, after H29's run:** the section on H29, points 5 and 6 at the top, the last guess, and "Where this is written". The rule for reading H29 is the plan's and was not touched.
- **Added after H29's word was known:** the recount's other K-means seeds, other deals and draws, and the word without the anchor's margin (`h29-second-read.txt`). They choose nothing, and the plan's words stand.
- **Corrected after code audit r57** (`results/h21/code-audit-20261228-r57.md`): points 2 and 3 at the top, the meaning of "the object's words", two bullets of section 3, a clause under "What this cannot show", and the section on the test pools below. No word, stored number or program changed.

## What this cannot show

- **How the language model used the text.** It was told to group by cause. A link in the rest shows that the description carries it, and not that the caption row used it.
- **That the link in the rest is about the failure.** It may be the road, the traffic, or a trace of the object in words that are as frequent without it. The describer saw the object when it wrote every word, except for the base twins.
- **How much each part adds.** The object words alone do as well as the full text, and the rest keeps half to two thirds of its margin on the deciding pool (about half with 20 other sets of random starts, code audit r57). The two overlap, so the margins do not add up.
- **That the cut removes the unseen object alone.** The listed words name ordinary things too, and the cut takes most of the traffic (critic's counts in the plan).
- **What a describer would write if the object were not in the picture.** That needs new descriptions.
- **That dealt types are a fair null in every way.** The matched deal ignores failures of the base twins, which made small shares a little too frequent in one case (code audit r56).
- **Whether the link on H29 survives without the object's words, and whether the models differ.** The word there is `cannot tell`, and no test compares the two pools.
- Anything about the three test pools, new routes or a locked word.

## If this question is asked on the three test pools

Nobody has run it there, because the descriptions are with Chris. Code audit r57 proposes that a plan for those pools fixes four things before its first number:

1. The margin is a median over 20 sets of random starts, and not read from two sets.
2. The groups are made once more with the description of each pair's base twin in the place of its own, for the pairs whose twin fails too. The describer never saw the object in those.
3. The likeness of the rests is counted without couples whose base routes name one scenario, and the number of units that still have couples is printed beside it.
4. A second deal lets pairs trade places only within one scenario. It is read only if at least 10 pairs can move.

## Where this is written

This report proposed three texts before H29's run (a84cccd8). They were reworked to hold both pools and are now in the NeurIPS mock paper (Appendix E, one sentence in Section 4.1 and the limits in Appendix G), `research/findings.md` (item 1 and open questions) and the limits of `results/h28/report.md` and
`results/h29/report.md`. In the ledger of looks at H28's pool D64 is look 31 (`results/h21/review-20261228-r68.md`, 43c8b262). H29's run is no look at that pool. The paper counts D64 as its 63rd reported post hoc check.
Code audit r57 of this report is look 32 there (ecf8e28c). It keeps both words, and its corrections are in this report and in the texts named here.

## Commands

From the repository root. H28's descriptions were read under `~/autoresearch-local/data/results/h28-captions`; none of their text, leftover words or group names is in any file here.

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src; D64=results/h21/d64-object-words
/opt/miniconda3/bin/python $D64/run.py > $D64/run.log            # checks, then results.json; 10 minutes
/opt/miniconda3/bin/python $D64/run.py --tables                  # every table, from results.json
/opt/miniconda3/bin/python $D64/recount.py > $D64/recount.txt    # 3 minutes
/opt/miniconda3/bin/python $D64/second_read.py numbers > $D64/second-read.txt    # 10 minutes; the second reader's program
/opt/miniconda3/bin/python $D64/second_read.py attack > $D64/second-read-attack.txt    # 3 minutes
/opt/miniconda3/bin/python $D64/second_read.py rounding > $D64/second-read-rounding.txt    # 2 minutes
/opt/miniconda3/bin/python $D64/second_read.py private > $D64/h29-second-read.txt    # 3 minutes; needs H29's private files; the lines above "H29, a recount" and the sentence on the columns were added by hand
/opt/miniconda3/bin/python -m pytest -q tests/test_d64_object_words.py    # 60 tests
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```

`results.json` SHA-256 b2216e6e. The hashes of the description files are in it (`descriptions_sha256`).
