# D64: do the descriptions follow the failure types without the words for the object? (report)

**Post hoc and descriptive.** The words for things and vehicles were cut from H28's stored descriptions, the rest was sorted into ten groups by one fixed rule, and those groups were scored like the caption row.

1. **No, it is not only the object's name.** On H28's primary pool (seeds 27 to 31) groups made from the rest still follow the failure types: they score 0.137, against 0.102 on average with dealt types, and none of 10,000 deals reaches their score.
2. **But the object's words matter more than other words.** Without them the margin over dealt types falls from 0.050 to 0.035. Only 3 of 1,000 random cuts that remove as much text cost that much. The plan's word is **`both`**, and a second set of descriptions gives the same word.
3. **The object's words are also enough on their own.** They are 14 of 87 words per description, and groups made from them alone score as well as groups made from the whole text (margin 0.049 against 0.050).
4. **The rest need not be about the failure.** It may be the road, the traffic, or a trace of the object that the word list misses. A list that uses no words at all, B3-behaviour, has a margin of 0.047. Descriptions of the same routes *without* the object are also alike within a type (share 0.010, 21 pairs).
5. **Why captions win stays open.** On H28's primary pool their lead is not shown in the first place. On seeds 30 and 31, where it is, these word groups do not show it even with the full text: `lead cannot be read`.

**The smaller pools are less clear.** On seeds 30 and 31 the rest follows the types in every read. On seeds 27 to 29 it is not shown to with the first descriptions (share 0.127) and it does with the second (0.033). H29's private drives were not read here. The command for them is tested, below.

**No locked word changes:** H28 stays `not_shown`, H29 stays `replicates`, and m23 stays frozen. Nothing is chosen. These groups are a tool to look at a fixed row and enter no comparison table. No correction is made for the number of values looked at.

Protocol `docs/research/experiments/d64-object-words/protocol.md` (46c6a3e9, corrected by a critic in 56bcea3d, 07:50 PST on 2026-12-28), committed before any code or score. Runner, tests and the private command followed (e7c7796f, 08:01), then the
output (45a5c2ed, 08:16). All numbers are measured on 2026-12-28, from `results.json`, unless a source is named.

**Words.** A **unit** is a failure type that counts. A **pair** is a route with the unseen object and the same route without it, its **base twin**. To **deal** is to hand the failing pairs out to the units again at random; only pairs with equally many failing drives trade
places (D63's matched deal). A list's **margin** is its score minus its mean score over 10,000 deals, and its **share** is (deals that score at least as high, plus 1) over 10,001. A list **follows the types** if its share is 0.05 or less.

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
| Rest by clause (whole stretches go) | 23.2 | 0.091 | 0.087 | +0.005 | 0.106 | -0.067 [-0.097, -0.040] | +0.013, 0.0016 | -0.058 [-0.092, -0.042] |

- **The plan's sentence for `both`:** groups made without the words for things and vehicles show a link to the failure types, and losing those words costs more than losing as much other text.
- **The tool is close enough to the caption row.** The full text follows the types, and its margin is more than half of the row's (the plan's anchor). Full text minus caption row is -0.010 [-0.027, 0.020]. The two sort the drives alike to 0.52 (adjusted Rand index, 1 is
  the same sorting), and the row's own six runs agree to 0.76.
- **The cost of the cut.** Random cuts take words that are not listed until as much text weight is gone (0.248 of it, the real cut 0.247). Their mean margin is +0.054, and 3 of 1,000 are at or below the rest's (cut share 0.004). With the second descriptions none is.
- **Whether the fall holds for other pairs is on the edge.** The stored interval of rest minus full text ends at -0.0001. In 3 of 4 other random streams it ends just above 0, at +0.0006 to +0.0015 (`recount.txt`). With K-means seeds 6 to 11
  (-0.030 [-0.047, -0.005]) and with the second descriptions it stays below 0 in every stream. The word does not use this interval.
- **Differences of about 0.01 say nothing.** Other K-means seeds alone move the full text's margin from 0.050 to 0.059. The rest *with* traffic holds more words than the rest and scores lower with seeds 0 to 5, but not with seeds 6 to 11 (0.031 against 0.030).
- **The rest by clause** follows the types with the second descriptions and not with the first. By the plan this counts one way only: for the first descriptions nothing follows, because three quarters of the text are gone.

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
- **The last two pools add up to the first.** They are not further results, and they decide nothing.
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
- **The road is a likely part of it.** Pairs of one type share the base scenario in 35% of cases, against 2% for other pairs (code audit r56, measured). That is not a leak. It belongs to the rest.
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
- **The rest never leads behaviour** (seeds 0 to 5: -0.024 to +0.004). This is no evidence that the captions' lead comes from the object, because the full text does not show the lead either.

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
| **A second reader's own program** | **Not done. The plan asks for it before anything is landed** |

## H29's private drives: the command is ready and was not run there

- **What was tested.** The plan's command ran on H28's pools of seeds 27 to 31 and of seeds 30 and 31, laid out like H29's folder (`pool/`, `a1/`, `a2/`). It gave the same scores and words as the main run, with other random streams, in 4 and 2 minutes. No H29 file was opened.
- **What it prints:** totals only, all at the end. If the pool does not give H29's known line, or a second process gives other groups, it stops and says so without a D64 number. Tests run it on made-up drives with marked types, routes, group names and words, to the end and into
  four crashes, and look for the marks. On real H28 files three broken inputs gave only the kind of error.
- **How to read it** is fixed in the plan ("H29's private drives") and is not changed here. It is to be run **once**, by the main session, after this report is public:

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src; D=~/autoresearch-local/data/results/h29
/opt/miniconda3/bin/python results/h21/d64-object-words/run.py --pool $D/pool/manifest.json $D/pool/routes.jsonl --texts $D/a1/h29/groups.json \
  --mapping $D/pool/mapping.json --caption $D/a1/axes.json --rival $D/pool/b3_behaviour.json --known-words ~/autoresearch-local/data/results/h28-captions
```

## Guesses against results

- **Right:** the anchor holds (70%); `both` was the likeliest word for the author (40%) and for the critic (35%); the second descriptions give the same word (65%); the twin likeness is at 0.05 or less (55%).
- **The rest by clause follows the types** had 35%. It does not with the first descriptions, as guessed, and does with the second.
- **Open:** H29 gets the same word as H28 (45%).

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
- **Added after the output:** `recount.py`, and one change to the private command (3a428f2b). It printed the two likeness values beside their shares. The plan allows the shares only. No stored number changed.

## What this cannot show

- **How the language model used the text.** It was told to group by cause. A link in the rest shows that the description carries it, and not that the caption row used it.
- **That the link in the rest is about the failure.** It may be the road, the traffic, or a trace of the object such as "stuck". The describer saw the object when it wrote every word, except for the base twins.
- **How much each part adds.** The object words alone do as well as the full text, and the rest keeps half to two thirds of its margin on the deciding pool. The two overlap, so the margins do not add up.
- **That the cut removes the unseen object alone.** The listed words name ordinary things too, and the cut takes most of the traffic (critic's counts in the plan).
- **What a describer would write if the object were not in the picture.** That needs new descriptions.
- **That dealt types are a fair null in every way.** The matched deal ignores failures of the base twins, which made small shares a little too frequent in one case (code audit r56).
- Anything about H29, the three test pools, new routes or a locked word.

## Proposed text, not applied

**`research/findings.md`, open questions,** in place of "Do captions win only because the describer names the inserted object that defines each failure type? No check here tests it. ...":

> Do captions win only because the describer names the inserted object that defines each failure type? For the match with the types: not only, on H28's primary pool (D64, post hoc, protocol 56bcea3d, measured, `results/h21/d64-object-words/report.md`). Word groups made
> without the words for things and vehicles still follow the types (score 0.137, dealt mean 0.102, share 0.0001; with the full text 0.158 and 0.108). Losing those words costs more than losing as much other text (3 of 1,000 random cuts cost as much), and groups made from
> them alone do as well as the full text. The rest may be the road: B3-behaviour, which uses no words, has a larger margin (0.047 against 0.035), and descriptions of the same routes without the object are alike within a type too (share 0.010, 21 pairs). Seeds 27 to 29
> alone do not show it with the first descriptions. Why captions *win* stays open: these word groups do not show the lead even with the full text. H29 is not read yet.

**The mock paper, Appendix E,** after "so they do not show whether the describer only names that object":

> A later check cuts every listed word for a thing or a vehicle from H28's descriptions and groups the rest by a fixed rule (post hoc, D64). On the five seeds these groups still follow the failure types: none of 10,000 deals reaches their score. The cut costs more than losing as much other text, so the
> object's name matters, but it is not the only link. What is left may be the road, because behaviour's list, which uses no words, follows the types as well.

**The limits of `results/h28/report.md`,** after "as in every caption result here":

> Post hoc (D64), groups made without the words for things and vehicles still follow the types on the primary pool, so the object's name is not the only link. The rest may describe the road.

`results/h29/report.md` needs no change before its own run. **Row for the ledger of looks at H28's pool:** one more for D64, with its recount (look 31, if code audit r56 is entered as the 30th). It puts new intervals on word groups and none on the locked lead.

## Commands

From the repository root. H28's descriptions were read under `~/autoresearch-local/data/results/h28-captions`; none of their text, leftover words or group names is in any file here.

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src; D64=results/h21/d64-object-words
/opt/miniconda3/bin/python $D64/run.py > $D64/run.log            # checks, then results.json; 10 minutes
/opt/miniconda3/bin/python $D64/run.py --tables                  # every table, from results.json
/opt/miniconda3/bin/python $D64/recount.py > $D64/recount.txt    # 3 minutes
/opt/miniconda3/bin/python -m pytest -q tests/test_d64_object_words.py    # 58 tests, 10 seconds
/opt/miniconda3/bin/python scripts/check_sealed_imports.py
```

`results.json` SHA-256 b2216e6e. The hashes of the description files are in it (`descriptions_sha256`).
