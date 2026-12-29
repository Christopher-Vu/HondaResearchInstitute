# D68: do compared methods start from the same chance level? An audit of published tables

**Locked 2026-12-28 at 23:56 PST, before any search was run and before any paper was opened for it.** This is the second lock. The review part at the end says what came before it. The commit that adds this file is the plan, and the report names it. After it nothing is changed, except the repairs that part 1 and part 7 allow by name. Text may be added only at the end, with a date and a reason.

No model is run, no drive is made and no file of any driving pool is opened. The audit reads public papers and does arithmetic on the numbers printed in them.

## Words

- A **known group** is a set of samples that share a cause of failure, and the benchmark's authors know it: planted, labelled or annotated. A **method** looks for such groups without being shown them. It returns one or more **returned groups**. Papers also say slices, subgroups or error clusters.
- The **pool** of a method is the set of samples that it can put into its groups: all scored samples, only the errors, one class, or the errors of one class.
- The **best match** of a known group is the highest score that any returned group gets on it. The more groups a method returns, the more tries it has.
- The **chance level** is the score that random groups would get on average, if they had the same number, sizes, nesting and pool as the method's own groups. **Taking chance off** moves the scale so that random groups score 0 and a perfect list scores 1.
- A **recovery rate** is the share of known groups that count as found, because their best match reaches a printed line. All other scores here are **averages** of best matches.
- The **own match** is the score that a method's true finds would get if lucky groups added nothing. A printed score does not tell it. It only tells the lowest and the highest value that it can have (part 5).
- A **comparison** is one table, one dataset or setting, and one printed score. Its **top two** are the method with the best printed score (the highest one, if higher is better) and the best other method.
- A **gap** is the distance between the chance levels of the top two. An order **changes** if the printed winner is behind the runner-up once chance is taken off.
- A **reading** is one way to compute the levels: with each method's own pool, with one pool for both, or with the errors inside the groups taken into account (part 4).
- A comparison or a paper is **open** if the numbers that are known allow both yes and no, or if they do not allow a computation at all.

## Question

In published comparisons of methods that find failure groups, **do the compared methods have different chance levels under the printed score, and does the order change when chance is taken off?**

Why it matters here: the study's own rule names winners when neither list has a signal, and D67 found on made-up pools that lists of different shape have different chance levels, which is a part of the cause. If other papers' tables have the same unequal start, the problem belongs to the field. If not, it is mostly ours.

**The answer has two parts.** The first is a plain count: how often do the top two return different numbers of groups, draw from different pools or use groups of different size, and how often does the paper not print it? This needs no chance level and nearly every paper can enter it. The second part is the level itself. It needs numbers that many papers may not print, so it may well stay silent (part 6).

## What was seen before this plan

- **One 2026 comparison that was computed while planning.** It led to this plan, so it is **the example** and **does not count** toward any word below. Its numbers are not checked against its code yet. Nothing is published here about a named paper before its numbers are checked and Jerry agrees (part 8), so its name is not printed either. Name and number stand in a private file. The SHA-256 fingerprint of that file is `d46653bb8867ac87b76dda717ad598ca61a0d9365bcda660a433386074d7f215`.
- **Domino, FACTS, LADDER and MCSD.** The planning step read parts of these four and noted how they score. **They do not count toward the main words.** The words are printed a second time with them, as an addition.
- **The writer** of this plan and its critics are language models, so they may have met any of these papers in training. They opened none, ran no search, and used no remembered result. The second critic opened two web pages, neither of them a paper: the front page of ar5iv and arXiv's help page about its web versions. Every number in this plan that looks like a score is made up.

## 1. Search

**Sources, in this order.** (a) The arXiv API and (b) the OpenAlex API, both searched in title and abstract. (c) The reference lists of the papers that are in, one round only.

**Nine names are already known:** the example, Domino, Spotlight, PlaneSpot, GEORGE, HiBug2, FACTS, LADDER, MCSD. They are **no source**. A paper with one of these names is in the list only if a string or a reference list finds it. If (a) and (b) together find fewer than six of the nine, the report calls the search weak. Names that nothing finds are screened after the list is closed. If they pass, their forms are filled, and they enter only the addition with the papers seen before.

**Dates.** First public version from 2019-01-01 (choice) to 2026-12-28. The version that was newest on 2026-12-28 is read. All strings are run on one day, within 14 days of the lock.

| No. | String. Quotes mean the exact phrase |
|---:|---|
| 1 | "slice discovery" OR "slice finding" |
| 2 | "error slice" OR "error slices" OR "failure slice" OR "failure slices" |
| 3 | ("blind spot" OR "blind spots") AND (discover OR discovering OR discovery) AND (classifier OR "image model" OR "image models" OR "neural network" OR "neural networks") |
| 4 | ("systematic error" OR "systematic errors" OR "systematic failures") AND (slices OR subgroups OR clusters) AND (classifier OR "vision model" OR "vision models" OR "neural network" OR "neural networks") |
| 5 | ("failure mode" OR "failure modes") AND (discover OR discovering OR discovery OR clustering) AND (slices OR subgroups OR clusters) |
| 6 | "hidden stratification" |
| 7 | (underperforming OR "low-performing") AND (slices OR subgroups) AND (discover OR discovering OR discovery) |
| 8 | ("unknown bias" OR "unknown biases" OR "bias discovery") AND (classifier OR "neural network" OR "neural networks") |
| 9 | ("root cause" OR "root causes") AND (clusters OR clustering) AND ("deep neural network" OR "deep neural networks" OR DNN) |
| 10 | ("failure clustering" OR "fault clustering" OR "clustering failures") AND ("machine learning" OR "neural network" OR "autonomous driving") |

**How many.**

1. Run every string in both sources and look **only at the number of hits**, without a title. This step also shows whether a source accepts the way a string is written. The counts and every repair are written down before the first title is seen. A string with more than 200 hits in a source gets the addition `AND (benchmark OR evaluate OR evaluation OR "ground truth")`. If it still has more than 200, a random 200 of its hits are taken.
2. Join all hits and drop doubles: the same arXiv number, or the same title when only its letters and digits are kept. Sort by title, then shuffle.
3. **Title and abstract** of the first 600 papers on this list are screened by both readers and settled. **Full texts** of those left are then read in the shuffled order, in batches of ten. Each batch is settled before the next one is opened.
4. **Stop** at the place in the shuffled order where the settled count reaches 30 papers in or 100 full texts read, or at the end of the list. A paper after that place is not used, even if a reader has opened it.
5. One round of reference lists: titles that contain slice, subgroup, blind spot, failure, error, bias, cluster or stratif, and that are new. They are shuffled and screened in the same way until 10 more papers are in, 40 more full texts are read, or the list ends.

All shuffles and random draws use `numpy.random.default_rng` with [68, 0, string, source] for step 1, [68, 1] for step 2 and [68, 2] for step 5. Source 1 is arXiv and 2 is OpenAlex. A shuffle is `.permutation` and a draw is `.choice` without putting back, both on the list sorted by title. The shuffle makes the papers that are read a random part of what was found, if a cap is met.

**The stop rule never looks at a result.** No chance level is computed before the list of papers is closed. If too few papers can be computed, the word is `too few papers`, and no string is added.

**Repairs that are allowed here.** The strings were written without trying them, since the writer was not allowed to run a search. If a source refuses the way a string is written, only its signs may change, not its words. If OpenAlex cannot be used without an account, Semantic Scholar's public search takes its place. Both are reported.

**Web pages in a fixed order.** A paper is read as a web page. arXiv is still adding web versions of older papers, and a few will never get one. So a missing page there must not push old papers out. The sources are tried in this order, and the first one that works is taken:

1. `arxiv.org/html/NUMBER`, the newest version.
2. `ar5iv.labs.arxiv.org/html/NUMBER`. It counts as a public web page of an arXiv paper. It shows one version only, and its front page says that it holds sources up to the end of November 2026.
3. The web page of the proceedings, the publisher or OpenReview, if it shows the full text.
4. Only then "PDF only". A PDF file is opened only if Jerry has said yes to that. Without his yes the paper is out for reason 6b, and the list names every address that was tried.

The reader writes down the source and its version and compares the version with the abstract page. If a source shows an older version, or a table in it is broken, the next one is tried. An older version is used only if nothing newer can be read, and it is marked. Numbers are copied from the page itself and never from a summary that a tool or a model wrote about it.

**The list.** Every screened paper gets one line: title, link, date of the first version, source, string, place in the shuffled order, the step at which it was decided, in or out, and one reason from the table below. A paper is dropped at title and abstract only for reason 1, 2, 6, 7 or 8.

## 2. Which papers are in

A paper is in if all of these are true. If several fail, the first one in the table is written down.

| Reason if out | The paper must |
|---|---|
| 1 | be about finding groups of samples on which a trained model fails |
| 2 | compare at least two methods that return groups, neither of them shown the known groups |
| 3 | score them against known groups of the same samples |
| 4 | use one of the score families of part 4, with the best match in either direction or a one-to-one match |
| 4b | (counted apart) the same, but it uses only a score that has chance taken off already, such as the adjusted Rand index |
| 4c | (counted apart) the same, but it uses only other scores that depend on chance, such as mutual information without a correction |
| 5 | print the scores as numbers. Bars and curves are not read off |
| 6 | have a public full text in English, inside the dates |
| 6b | (counted apart) have a text that this audit may open, after all sources of part 1 were tried |
| 7 | not be the example and not be written by this study |
| 8 | not be another version of a paper that is already on the list |

**Three kinds of paper are in on purpose,** because leaving them out would push the answer toward "common": papers whose methods return one group each, papers that give every method the same number of groups, and papers that do not print what the arithmetic needs. The last kind counts as `open` in every word. Papers of reason 4b have equal levels by design. So every word is printed a second time with each of them counted as `no`.

**Which comparisons of a paper.** All tables in the main text that score at least two methods, and the appendix only if the main text has none. A table that holds only versions of one method is left out. If a table prints both the settings and their average, the settings are taken. If it prints only the average, that is one comparison. A number that is printed twice counts once.

- **One value of k and one line per table.** If the same run is printed with several values of k, or several lines of a recovery rate, the one that the text names as its main one is taken, else the first in the table.
- **One main score per table.** If a table prints several scores for the same runs, all enter the word of their own score family. Only one enters the words for all scores together: the one that the text names as its main one, else the first in the table.
- If a paper has more than 12 comparisons with a main score, 12 are drawn with [68, 3, place of the paper on the list]. The other scores of a drawn table and setting come with it.

**The top two.** The best printed score, and the best of the methods that are not a version of the same method (an ablation, another setting or another backbone, by the paper's own words). A method that was shown the known groups, a row of random groups and a row of true labels are never in the top two. If several methods share the second place, all of them are entered, and a word is given only if it is the same against each. If several share the first place, the first in the table is entered as winner and the others as runners-up. The gap is read, and the order gets no word, since the table names no winner. Such comparisons are counted apart.

## 3. Which numbers are taken

**What the readers get.** They get one text file with the entries, the rules for each entry and one filled form. It says nothing about what an entry does to a word, because a reader who knows that can steer. They do not get this plan. The text is final. It is not in this repository, because a reader who opens the repository would find the made-up papers of part 7. Its fingerprint is fixed here, and the text is published with the report.

| Text for | SHA-256 fingerprint |
|---|---|
| the searcher | `26eef1b86e5b049bcd1f112a93a1129d7c204af406e048ce0c954434723e7318` |
| the screeners | `e92970b86274abb8ffa1f6dd92d07aa204ba80548d4b27d32a8add1f3572a594` |
| the readers who fill forms | `323cb3abea2e14ac1ca2d586fe79a0c9a44cee5c916ca5da20d25d3fedb2b8a4` |

**How entries are written.** For each comparison a reader fills one form. The names in the first column below are the names in the file that the program reads. A number that is not known, or an entry that does not apply, is `null`. A number that is known only as a range is `[lowest, highest]`. "At most 20 groups" is `[1, 20]`. A choice that the text does not settle is `"not said"`. Every number has a line in `evidence` with the page, table or code line it comes from, and the words as they stand there.

| Entry of the comparison | Content |
|---|---|
| `id`, `main_score`, `control`, `percent`, `tie` | table and setting; is it the main score of the table; is it a pair of versions (part 7); are the scores printed in percent; do several methods share the first place |
| `score` | `precision_at_k`, `precision` (of whole groups), `jaccard` or `f1` (also called Dice) |
| `k`, `divided_by` | only for precision at k: the k, and what a group with fewer than k samples is divided by: `k` or `size` |
| `recovery` | for a recovery rate: `{"line": t, "strict": true or false}`. The line is a share between 0 and 1, also in a table in percent. Strict means that the score must be above the line. A rule with two lines is `{"precision": a, "coverage": b}` |
| `side` | `known`: for each known group the best returned group. `returned`: for each returned group the best known group, as in purity |
| `match` | `best` or `one_to_one`. `null` for any other rule, also if several returned groups together must cover a known group |
| `weighting` | only for `returned`: `equal`, or `size` if large groups count more |
| `samples`, `errors` | number of scored samples, and of the model's errors among them |
| `counts` | what the score counts as a member: the `whole` known group, or only its `errors` |
| `known` | the known groups behind the printed score: `size`, `errors` in it, `weight` in the average, `class_samples` and `class_errors` for methods that work class by class or settings with their own samples, and `count`: how many known groups the line stands for |
| `known_overlap` | `own list`: there is one known group only, or each has its own samples or run and so its own returned list. `separate` or `overlapping`: one list is scored against all of them, and a sample can be in one or in several |
| `mixed` | true if one printed average runs over settings whose sizes are printed only as a span |
| `same_shape` | true only if the text says that both methods have the same pool, number, sizes and overlap of groups, **and** one of these numbers is not printed |
| `winner`, `runner_up`, `random_row` | one entry for each method, as below. `runner_up` is a list |

| Entry of a method | Content |
|---|---|
| `name`, `printed`, `error`, `runs` | the printed score as a text of digits, its printed error, the number of runs |
| `pool` | `all`, `errors`, `class` or `class errors`: **the samples from which the scored places can come** |
| `groups_allowed`, `groups_returned`, `groups` | how many groups it may return, how many it returned, and how many **entered the score**. The arithmetic uses the last one |
| `sizes`, `smallest`, `covers` | for precision at k `sizes` is `null`, unless the text says that a group has fewer than k samples: then the scored places of each group. For other scores all sizes, nested groups as a tree: `[[300, [100, 80]], 200]`. Then the printed smallest size, and whether the groups hold the whole pool |
| `overlap` | `separate`, `nested` or `overlapping` |
| `error_share` | the printed share of errors among the samples in its groups, if there is one |

For each paper: `paper` (title), `source`, `older_version`, `reviewed`, `prints_chance` (a chance level or a random row), `chosen_by_score` (were settings chosen by the score), `clumps` (do samples come in clumps, such as frames of one video), `evidence` and `comparisons`. The entry `seen`, for papers that were seen before this plan, is added when the forms are settled. The readers do not know about it.

**The program refuses what it does not understand.** Before any word, `entries.py` checks every entry against a list of allowed values. Every entry must be there. Counts are whole numbers. The line and all shares lie above 0 and at most at 1. The winner is not printed below the runner-up. Some entries are checked against each other, such as `groups` and the length of `sizes`. A form that fails goes back to settling and never into a word.

**How overlap is entered.** The word decides much, so it is fixed here.

| The text or code says | Entry |
|---|---|
| Each sample goes to exactly one group: K-means, a mixture with the most likely part, the leaves of a tree, one cut of a hierarchy, connected regions of a density method | `separate` |
| The k scored samples are taken from the samples assigned to that group, in one of the cases above | `separate` |
| Every group lies inside another one or shares no sample with it: several cuts of one hierarchy | `nested`, with the sizes as a tree |
| Groups come from rules, words, captions, concepts, regions around a point or repeated searches, and nothing says that found samples are taken out | `overlapping` |
| The k scored samples are the k best of **all** samples for each group (soft clustering), or nothing is said | `not said` |
| The best of several runs | all groups of all runs in one list, `overlapping` |

**How the pool is entered.** Three made-up examples. (1) K-means on the errors, and each group's ten samples nearest to its centre among these errors: `errors`. (2) K-means on the errors, but then the ten nearest samples to each centre among **all** samples: `all`. (3) A mixture fitted for each class on all samples, using the errors inside the fit: `class`, since correct samples can get into the groups. If each setting of an average has its own samples, the numbers of the setting go into `class_samples` and `class_errors`, and the pool is `class` or `class errors`. For a method that works class by class, only the groups of the known group's class are counted. If a known group spans several classes, such a method cannot be computed.

**Where a missing value may come from.** If a value is not in the paper, its appendix or its supplement, the reader looks in the authors' released code or result files, at the newest commit on 2026-12-28, for the setting of the printed run. Code is read on its web page and not run. A default value counts if it stands in the authors' own script that makes this table. A default value of a library that they call does not count. No copy of a paper goes into the repository. After that this table holds.

| Still missing | What is entered | What the program does |
|---|---|---|
| Which pool | `not said` | It takes both `all` and `errors` |
| Number of groups | the printed range, or [1, largest number], else `null` | It takes both ends. `null`: the comparison cannot be computed |
| Sizes of the groups | `null` | For precision at k: k places in each group. Else limits over all sizes from the smallest to the pool |
| How the groups overlap | `not said` | Limits for any overlap. All words are printed a second time with such lists read as separate |
| `size` of a known group | from a printed share, with its rounding as a range, else `null` | `null`: every size from the number of its errors, or 1, to the pool. If the arithmetic does not need the size, nothing |
| `errors` in a known group | from its printed error rate, with the rounding as a range, else `null` | `null`: every number that is possible |
| `samples`, `errors` | the dataset's official split if the paper says that it uses it; errors from a printed accuracy, with the rounding as a range; else `null` | `null`: cannot be computed, if the arithmetic needs it |
| Number of known groups | `count` is `null` | An average is computed for one. An order cannot change for sure |
| Sizes behind an average over settings | the printed smallest and largest size as a range, and `mixed` is true. **Never the mean size** | It takes every size of the range |
| `counts`, `divided_by`, `strict`, `weighting` | `not said` | It takes both ways |
| k, the line, `side` or `match` | `null` or `not said` | Cannot be computed |
| `covers` | `not said` | The same as false, which gives the wider limits |
| Any of these, but the text says that both lists are alike | `same_shape` is true | The gap is 0 whatever the number is, so both words are `no` |

**A comparison that cannot be computed is `open` in all words,** whatever number is missing. Without this rule a missing number of groups would leave the count while a missing known size would stay in it, and the kind of missing number would decide the word.

**Shared unknowns are taken once.** `samples`, `errors` and the known groups are the same for both methods. So the program computes gap and order at each value for both methods together: at up to 50 sets of values, evenly spaced, with both ends. Ranges of several known groups run from low to high together. Sets that cannot be true together, such as more errors in a group than samples, are left out. What belongs to one method (its pool, its number of groups) is combined with every value of the other. A word is given only if it is the same in **every** one of these cases, and a gap must also have the same direction in all.

**Why never the mean size.** With 5 groups, precision at 10 and two settings whose known groups hold 2% and 60% of the pool, the average level is 0.423. The level at the average size is 0.482. The mistake is as large as the line of part 6.

**Never used:** a value read off a figure, another paper's value, a usual or default value that the paper or the authors' own script does not tie to its run, or a reader's memory. No author is written to in this audit.

## 4. The chance level

**The null.** The method's groups stay as they are. The m members of the known group are laid at random into the method's pool of M samples, and each way to do this is equally likely. This is the same as keeping the known group and drawing random groups of the method's shape.

**Scores.** For a returned group of n samples, x of them members of the known group, and s the full size of the known group that the score counts against:

| Family | Score of one group | Note |
|---|---|---|
| Jaccard | x / (n + s - x) | |
| F1 | 2x / (n + s) | |
| Precision at k | x / k | the group is its first k samples, so n = k. A group with fewer than k samples is divided as the paper says. If it does not say, both ways are taken. In a rule with two lines and division by k, only the first line is divided by k |
| Precision of a whole group | x / n | |
| Recovery rate | share of known groups whose best match reaches the line | on any of the scores above |

Every score rises with x. So for each value v there is a largest number of members c(n) that a group of n samples can hold without scoring above v. C(a, b) is the number of ways to choose b out of a.

```
one group        P(x) = C(n, x) C(M - n, m - x) / C(M, m)

separate groups  P(best <= v) = sum over x1 <= c(n1), x2 <= c(n2), ... of
                 C(n1, x1) C(n2, x2) ... C(M - n1 - n2 ..., m - x1 - x2 ...) / C(M, m)

nested groups    the same sum, from the inside out. A group with groups inside it can hold x <= c(n) members in
                 W(x) = sum over y of W_inside(y) C(n - sizes inside, x - y)  ways, and W(x) replaces C(n, x)

chance level     sum over all values v of  v [ P(best <= v) - P(best <= next lower value) ]

recovery rate    P(best >= line) = 1 - P(best < line)

any overlap      low:  the highest mean score of one of the groups alone. For a recovery rate the group that reaches the line most often
                 high: the level that follows from P(best >= v) = min(1, sum over groups of P(score of the group >= v))

no sizes, only K low:  the lowest mean score of one group, over all allowed sizes (from M / K up if the groups cover the pool).
                       For a recovery rate 0
                 high: P(best >= v) = min(1, K times the highest P(score >= v) over all allowed sizes)

one-to-one       low:  the average of the lowest mean score of one group, if there are at least as many returned as known groups, else 0
                 high: the high limit of the best match, since a one-to-one match can never beat it

best known group the roles change: the known groups are the tries, and the returned group is what is laid into the pool.
for a returned   Without sizes, for precision: low is the largest share of one known group in the pool, high is the sum of these shares
group
```

- **The average** over several known groups is the average of their levels, with the paper's weights. This is exact, also if the groups depend on each other.
- **Exact or simulated.** A recovery rate of separate groups is always computed exactly. For all other scores a list of up to 40 groups with up to 20 scored samples each is exact. Every other separate or nested list takes 200,000 random deals with seed [68, 4], and its level is a range of four standard errors to each side.
- **Equal lists have equal levels,** also if only limits are known. Two lists count as equal if nothing about either of them is missing and pool, sizes and nesting are the same. If the overlap is not known, the same numbers can hide different lists, so such a pair stays a range.
- **Separate groups with too few samples.** 25 separate groups with ten places each need 250 samples. If the pool has only 200 errors, some groups must have fewer than ten. Then the program takes every size from 1 to k, the level becomes a wide range, and the report counts such comparisons. The same holds for one group with fewer than k samples in its pool.
- **Ten places in nested groups** can be the same ten samples, so for precision at k nested groups count as groups with unknown overlap.
- **Large groups without printed sizes** are taken in blocks of one percent above 100 samples. Inside a block the program mixes the largest size and the lowest hurdle, so the limit stays safe.
- **In the direction of the returned groups** the number of returned groups gives no tries. So two methods with the same pool and the same k have equal levels, also if nobody says how the known groups overlap: both methods share them.

**Three readings.** A comparison is read up to three times.

1. **Own pools:** each method with its own pool. This is the main reading.
2. **One pool for both,** if the pools differ: the same groups, first with both methods in the winner's pool and then with both in the runner-up's pool. The reading says `yes` or `no` only if both pools say so, else it is `open`. One pool alone is not enough. If the known group is rare among all samples, both levels are near 0 there, and the gap vanishes by construction. A made-up case: 15 groups of errors against 5 groups of all samples, 10,000 samples, 1,000 errors, a known group of 50 with 40 errors, precision at 10. Among all samples the levels are 0.055 and 0.023, among the errors 0.169 and 0.117.
3. **Errors inside the groups:** if the paper prints the share of errors in the groups of each method that draws from correct samples too. A list with a share of errors h is then dealt from a smaller pool: M' = m / (h m_e / E + (1 - h) m_c / C), where E and C are the errors and correct samples in the pool, and m_e and m_c are the known group's members among them. On the six made-up cases of the test this agrees within 0.002 with groups whose places are dealt one by one. A method whose pool is the errors keeps it. This reading is used only for the best match of a known group, because in the other direction the number of returned groups gives no tries.

**Only reading 1 is needed.** If reading 2 or 3 cannot be computed, because a number is missing or because the groups do not fit into the other pool, that reading is `open`.

Reading 1 alone is unfair to a method that draws from all samples and uses the errors inside its fit. A made-up case: 2,000 samples, 200 errors, a known group of 60 errors and 40 correct samples, 10 groups, precision at 10. The level is 0.53 for the errors and 0.17 for all samples, a gap of 0.36. A list with 80% errors in its groups gets 0.46 without knowing the group, so a fair gap is 0.07. **So reading 1 alone never gives the word `common`.**

**What these levels look like** (sizes made up, from the program). Separate groups:

| Precision at 10, pool of 2,000. Share of the pool in the known group | 1 returned group | 5 | 15 |
|---:|---:|---:|---:|
| 5% | 0.050 | 0.135 | 0.192 |
| 20% | 0.200 | 0.351 | 0.435 |
| 40% | 0.400 | 0.580 | 0.670 |

| Equal groups that hold the whole pool of 1,000, known group of 100 | 5 returned groups | 10 | 40 |
|---|---:|---:|---:|
| Jaccard | 0.091 | 0.080 | 0.052 |
| F1 | 0.167 | 0.148 | 0.098 |

**The gap rule is nearly met by construction for precision at k, and this must be said wherever the word is used.** For known shares from 10% to 60% and separate groups in one pool of 2,000, the levels at k = 10 are 0.05 apart as soon as one method returns about twice as many groups: 1 against 2, 5 against 9 to 11, 10 against 20 to 23. So for this score `common` mostly says that published methods return different numbers of groups. The score matters too: the 5 against 40 groups of the table are 0.039 apart in Jaccard and 0.068 in F1. This is why each score family is printed first, and why part 6 adds counts that are not built in.

**`no` can be built in as well.** In a pool of 1,000 with equal groups that hold all of it, from 2 to 50 groups, the levels of Jaccard are never more than 0.038 apart for a known group of 2% and 0.008 for one of 5%. For F1 it is 0.014 at 5%. A recovery rate with the line at half of ten places and a known group of 10% goes only from 0.0015 with one group to 0.0375 with 25. Such comparisons can only say `no`. The program counts those whose levels are both under 0.05, and part 6 says what they may not carry alone.

**Why this null.** It changes one thing, the link between the groups and the known group, and it keeps everything that a method gets without any link: the number of tries, the sizes and the choice of samples. Any method can reach this score by drawing lots.

**Where it can mislead.**

1. **Overlap or sizes are not printed.** Then the level is a range. The low end takes all groups as the same samples. So for precision at k in one shared pool both ranges start at the same low end, such a pair can never say `yes`, and it says `no` only if both ranges are short. Even 10 groups against 10 groups stay `open`.
2. **Clumps.** If samples come in clumps and a list follows the clumps, its luck varies more. Then the level is too low. This is noted and not repaired.
3. **Settings chosen by the score,** such as the best K, have had more tries than K shows. The level is too low. Noted, not repaired.
4. **It is an average and no test.** A score above the level can still be luck, and nothing here says how often.

## 5. Taking chance off

**Main correction:** (printed score - chance level) / (1 - chance level). This is old advice for comparing two clusterings and not an idea of this study.

**It describes the table and not the methods.** A printed score mixes true finds and lucky groups, and luck differs from run to run. So two methods with the same printed score and the same level can have different own matches. And the main correction can change an order by luck alone. In the twelve cases of the test neither method finds anything (400 known samples of 2,000, precision at 10 with the line 0.5, 5 or 10 known groups, 30 against 2 or 20 against 5 returned groups, 1, 5 or 50 runs). There the main correction changed the order in 27 to 59 of 100 tables. So the audit asks a second question: **does the order change for every own match that the printed scores allow?**

**For an average the answer is never yes.** The highest own match behind a printed average is the printed score itself, because luck may have added nothing. The winner's printed score is not below the runner-up's, so the winner may always be truly better. A tighter upper end was in the first lock. It dealt the lucky groups as if the true find held no members, and in a small pool it gave a false word. So for a computed average the order in every reading is always `no`, and only recovery rates can say `yes`.

An example with made-up numbers: precision at 10, a known group with 20% of one shared pool. The winner returns 15 groups and prints 0.46, the runner-up returns one group and prints 0.45. The main correction gives 0.04 and 0.31, so the order changes. But the winner's own match can be anything up to 0.46. So the winner may really be better.

**For a recovery rate the two ends can be computed,** because a known group is found or not. Let F be the number of known groups, K the number of returned groups, and p(K) the chance that luck reaches the line for one known group.

```
after f true finds   printed rate = f/F + (1 - f/F) x (chance of luck for a known group that is not found)

highest own match    the least luck: every find uses up the returned group that was most likely to be lucky.
                     largest f/F with  f/F + (1 - f/F) x p(K - f) <= printed rate + margin

lowest own match     the most luck: the members of the found known groups have left the pool, so the others are more common
                     in what is left, and up to f returned groups are used up or none.
                     smallest f/F with  f/F + (1 - f/F) x (this chance) >= printed rate - margin

margin               2 x sqrt( sum over known groups of p (1 - p) / runs ) / F,  with runs = 1 if the number is not printed
```

- A printed rate can be the mean of several runs with different finds, so mixtures of two values of f are allowed as well.
- If the levels of the known groups differ, the highest end takes the groups with the highest levels as found, and the lowest end those with the lowest.
- **How the known groups lie to each other decides which luck is possible.** `own list`: each known group has its own returned list, so a find changes nothing for the others. `overlapping`: the found members do not leave the pool. `separate` or `not said`: as above.
- If the overlap of the returned groups is not known, or if they are nested, one find can use up all of them. Then the least luck after a find is 0.
- **The assumption:** a known group that is not found lies at random in the samples that are left. This is the null of part 4 for the part of the list that is no find.
- For a rate in the direction of the returned groups, a one-to-one match, a rate with unequal weights or an unknown number of known groups, the two ends are not computed. Such an order can be `no` or `open`, and never `yes` in every reading.

**How well this holds.** On 250 made-up cases of the test with a known number of finds, in pools from 100 to 1,000, the true share lay between the two ends every time. The main correction alone missed it by more than 0.05 in 78 of them. In the twelve cases without any signal, one of 3,600 tables came out as a sure change. Without the margin the second critic found 17 to 33 in 100.

An example with made-up numbers: ten separate known groups of 200 in a pool of 2,000, precision at 10 with the line 0.3. The winner returns 15 groups, truly finds 6 of 10 and prints 0.804. The runner-up returns 5 groups, truly finds 5 of 10 and prints 0.600. The main correction gives 0.411 and 0.425, so the order changes, although the winner is really better. The ends say that the winner's own match can be as high as 0.63, so the order in every reading is `no`.

**An order changes in every reading only if the winner's highest own match is below the runner-up's lowest one,** in each reading of part 4. If the main correction keeps the order in a reading, that reading says `no`.

| Fault or odd case | What is done |
|---|---|
| **Ties and rounding.** 0.82 against 0.83 can be a tie | An order changes only if it does so for every value that rounds to the printed ones. No value goes below 0 or above 1. Two neighbours at equal levels are `no` |
| **A score below chance** | The main correction stays negative. Both ends of the own match are 0. So an order never changes for certain if the runner-up is not above chance |
| **A level of 1,** for example if all errors belong to the known group | There is nothing to divide by. The order is `open` in the main reading |
| **Scale.** Near a level of 1 the division blows small differences up | The rounding is blown up too, so such pairs become `open` by themselves |
| **The top is not always 1.** Ten samples from a known group of 100 cannot have a Jaccard above 0.1 | 1 is used for all. This is one more reason why the main correction is only a description |
| **Averages.** Correcting an average is not the average of the corrected scores | Averages get the main correction only, and no sure word |
| **An average or a rate over sizes that are printed only as a span** | It can say `no`. It can never say that an order changes in every reading |
| **Printed errors that overlap** | Such changes are counted apart |

**Plain subtraction is no check.** If the order changes in the main correction and the runner-up is not below chance, it also changes when the level is only subtracted, because the division helps the method with the higher level. So plain subtraction can never object, and it gets no word.

## 6. How to read it, fixed now

**First the plain counts.** They need no chance level, no overlap and no ten decided papers. For the top two of each main-score comparison:

| What the top two share | Answers |
|---|---|
| Number of returned groups that entered the score | `equal`, `different`, `not printed` (also if a range leaves it open) |
| Pool | `equal`, `different`, `not said` |
| For precision at k the k and the scored places, for other scores the group sizes | `equal`, `different`, `not printed` |
| Does the paper print a chance level or a random row? | yes, no |

If several methods share the second place, one different entry makes the answer `different`. **A paper counts once:** with the answer that more than half of its comparisons give, else as `mixed`. Printed are all counts and the exact 95% interval for the share of `different` among `equal` and `different`. The papers seen before are left out.

The sentence that may be used is fixed: "In A of N papers the two best methods return different numbers of groups, in B the same number, and C do not print it", and the same for the pool and the sizes. All numbers stand together, the mixed papers too. Next to it stands: a different number of groups gives a different number of lucky tries. It does not say how far apart the levels are, and for a match in the direction of the returned groups it changes nothing.

**One reading of one comparison.** The gap is `yes` if the two levels are at least 0.05 apart over their whole ranges, `no` if they are nearer than 0.05 over their whole ranges, else `open`. The order is `yes` if the winner's range lies fully below the runner-up's, `no` if it does not lie below it anywhere, else `open`.

**One comparison gets four words.**

| Word | Which reading |
|---|---|
| Gap, main | own pools |
| Gap, every reading | `yes` only if all its readings say `yes` in the same direction. `no` if one says `no` or two point in opposite directions. Else `open` |
| Order, main | own pools, main correction |
| Order, every reading | `yes` only if the winner's highest own match is below the runner-up's lowest one in all readings. `no` if one reading says `no`, and for every average. Else `open` |

The readings are joined **inside** the comparison, before anything is counted. A comparison that cannot be computed is `open` in all four.

**One paper counts once,** however many tables, datasets or settings it has. For each of the four words: `yes` if **more than half** of its comparisons say `yes`, `no` if fewer than half would say it even with all open ones as `yes`, else `open`. Exactly half is `open`. A paper without one computed comparison is `open`. The number of such papers stands in every sentence that uses a word, and so does the number of comparisons behind it.

**The field.** Counted are all papers that are in, open ones included. The papers seen before are left out.

| Question | Word | When |
|---|---|---|
| **Are unequal levels common?** | `too few papers` | fewer than 10 papers say `yes` or `no` in the main reading |
| | `common` | more than half say `yes` in the main reading, and more than half say `yes` in every reading, with at least 10 papers decided there too |
| | `common only through the choice of samples` | more than half say `yes` in the main reading, but fewer than half would say it in every reading, even if all open ones did, with at least 10 papers decided there too |
| | `not common` | fewer than half would say `yes` in the main reading, even if all open ones did |
| | `cannot tell` | anything else |
| **Does the order change?** | `too few papers` | fewer than 10 papers say `yes` or `no` in the main reading |
| | `the order changes in X of Y papers` | X, at least 2, papers say `yes` in every reading |
| | `cannot tell` | X is under 2, but with the open papers it could be 2 |
| | `the order depends on how chance is taken off in Z of Y papers` | at least 2 say `yes` in the main reading, and enough papers say `no` in some reading that X stays under 2 |
| | `leaves the order` | fewer than 2 would say `yes` in the main reading, even if all open ones did |
| | `cannot tell` | anything else |

- **0.05, 10 papers and "at least 2" are choices.** 0.05 is a difference that a reader of a table would see. It is **not** a line below which all is well: on H29's drives a mean lead of 0.0089 without any signal went with 96 false winners in 200 tries. So `not common` does not say that the usual comparisons are fair. Ten papers are few: 6 of 10 has a 95% interval from 26% to 88%. "At least 2" is weak if many papers are read, and this is why the count is a part of the word.
- **`the order depends on how chance is taken off` counts changes in printed numbers.** Lists without any signal reach it often by luck (part 5). Next to it stands: this does not say that a runner-up is better, or that a claim is wrong.
- **The interval is always printed:** the exact 95% interval (Clopper and Pearson) for the share of `yes` among the decided papers.
- **The gap is read between the top two and not between any two methods,** because their order is what a paper claims, and because a long table would nearly always hold one unequal pair.

**The order in which results are printed.** The numbers of `yes`, `no` and `open` always stand before a word.

1. The plain counts.
2. **Each score family**: precision at k, precision of whole groups, Jaccard, F1, recovery rate. With at most 40 papers in five families most of these words will be `too few papers`, so here the counts are the result.
3. All main scores together. If more than half of the papers behind `common` or `not common` use one score family, the sentence must name it.
4. Directly beside it, always: the same with lists of unsaid overlap read as separate. If only this one gives a word, one sentence may be written: "If all groups whose overlap is not said were separate, unequal levels would be common (or not common). The papers do not say so." It stands in no title and no abstract, and no step of the table below follows from it.
5. The same words again: with comparisons as `open` whose levels are both under 0.05; with the papers seen before; with the papers of reason 4b as `no`; for peer-reviewed papers only. **If a word differs in one of these, both are printed wherever the word is used.**
6. **Counts that are not built in.** (a) In how many papers the winner has the **higher** level: if levels had nothing to do with winning, about half would be expected. One paper counts once, with the answer of more than half of its computed comparisons, and the interval is printed. (b) In how many comparisons the gap is larger than the printed lead, and how often it then is the winner that has the higher level. (c) In how many comparisons the order changes in the main correction, and in how many of these it does so in all readings of the pool as well. "Every reading" joins two doubts, the pool and the own match, and this count shows the first one alone.
7. What a doubter can check later: papers found, screened and dropped for each reason; papers read in an older version; comparisons that cannot be computed, by cause; comparisons whose levels are both under 0.05; comparisons with more places than the pool holds; comparisons with a shared first place; changes with overlapping printed errors; papers whose settings were chosen by the score or whose samples come in clumps; random rows that fit, that do not fit and that test nothing; pairs of versions by their gap; the share of entries on which the readers agreed.

**What I expect** (guesses, not measurements). The plain counts will give numbers. The words about levels will probably be `too few papers` or `cannot tell`. The second critic and this repair each drew made-up fields of 40 papers in which many papers leave numbers out, and there the main words were one of these two in nearly every draw. That is a result of the assumptions and says nothing about real papers. It is no reason to loosen a rule: a paper that does not print its overlap leaves its level open. If there is a word, I expect `yes` for precision at k, mostly `no` for Jaccard, and F1 between them, since its levels move nearly twice as much as Jaccard's. I do not expect two papers whose order changes in every reading. A third or more of the papers may have no computed comparison.

**What each result means for the study.**

| Result | What follows |
|---|---|
| The plain counts, whatever the words are | The sentence above may be used. It can support the advice to print the number, sizes, overlap and pool of the groups, and nothing more |
| `common`, and the order changes in at least 2 papers | The unequal start is a problem of the field, and it reaches printed claims. The next step is to rerun published methods on public data with shuffled groups, if Jerry agrees to the downloads |
| `common`, and any other word for the order | Only this may be said: "compared methods often start from different chance levels", with the note on precision at k from part 4. No sentence may say that published winners are wrong. The rerun is still worth asking for, since only it can count false winners |
| `common only through the choice of samples` | Only this may be said: "methods that group the errors are often compared with methods that group all samples". This is about how benchmarks are built and not about lucky tries |
| `not common`, also with comparisons as `open` whose levels are both under 0.05 | The fault is mostly ours. The plan for a general paper on evaluation stops here, and the study stays a case study on driving. The report says so in its first line |
| `not common`, but not with those comparisons as `open` | Only this may be said: "many published scores are so low by chance that their levels cannot be far apart". It does not say that the fault is ours |
| `too few papers` or `cannot tell` | Nothing is said about the levels in the field but this: how many papers do not print what one needs to compute them. The general paper gets no support from this part |

## 7. Readers and controls

1. **Screening.** Readers A and B screen alone. If they differ at title and abstract, the full text is read. If they differ on the full text, a third reader decides from the paper and writes the reason. The settled count stops the search (part 1).
2. **Closing the list.** The settled list is closed before anyone fills a form.
3. **Forms.** A and B fill all forms, each alone, from the reader text of part 3. Neither sees the other's forms, this plan, the numbers of the example, this repository or any chance level. Their forms are closed at the same time.
4. **Made-up papers.** Nine short made-up texts from `controls.json` are given to both readers among the real ones, shuffled with [68, 5]. The words that must come out were fixed with this plan: identical lists; identical lists with a shared unknown; equal numbers of groups with different sizes; a known gap; an order that changes in the main reading only; an order that changes in every reading; a gap that comes only from the pool; an unsaid overlap; a missing number. **If one of them comes out wrong, no word is read** until the cause is found.
5. **Pairs of versions.** For each paper, the first table with two versions of one method whose lists are alike in number, sizes and pool gives one more form, marked `control`. It enters no word. **Only a pair whose gap is `yes` stops the reading,** because alike lists cannot have a sure gap. A pair that is `open` or cannot be computed only shows that the paper does not print a number. A pair with `same_shape` tests nothing, since the program then writes `no` without a computation. All four kinds are counted in the report.
6. **Printed random rows.** If a paper prints a row of random groups and says how they were made, the row gets an entry too. The program computes its level and a window: four standard deviations of its mean to each side, for the printed number of runs or else for one. If the printed score, with its rounding, lies outside the window, the null is wrong for that paper: all its words become `open`, and the report counts it. If it lies inside, the null counts as tested only if the window reaches no further than 0.1 to each side. Else the row is `not testable`, and so is a row without its number of groups. For 10 groups with a level of 0.41 the window is 0.37 to each side with one run, 0.16 with five and 0.07 with thirty.
7. **Agreement.** The report prints the share of entries that agree, for each kind of entry, before anything is settled. Numbers agree if they are equal as printed.
8. **Settling.** The third reader sees both entries without names, opens the place each one points to, and picks the one that the text supports. If the text supports neither or both, the entry is missing, and the last table of part 3 holds. A form that `entries.py` refuses comes back here with the name of the entry only. Nobody computes a level before all entries are settled and no form is refused.
9. **Second program.** Reader B writes a simulation from part 4 without opening `chance_level.py` or `comparisons.py`. For every list that is computed without a range, the two levels must agree within 0.001 plus four joint standard errors. Where the exact formula exists, the simulation is compared with it. If one does not agree, no word is read until the cause is found.
10. **The papers that matter most.** For every paper with `yes` for a changed order in the main reading, a person opens the paper and checks each number behind it. The readers are language models, and two of them can make the same mistake. If two different model families can be used, A and B are not from the same one.

**Repairs that are allowed here.** After the forms are closed, an entry changes only for a mistake that is shown from the source, or because the program refuses it. The program changes only if it stops with an error or breaks a rule of this plan. The repair gets a test on a made-up case. The report lists every such change with the words before and after it.

## 8. What is not claimed, and what stays private

- **An unequal chance level is no error by the authors.** To choose from the errors, or to return more groups, can be a good design. The audit describes the score and the table. It says nothing about people, intent or care.
- **A changed order does not say that the runner-up is better.** It says that the printed lead does not settle the question.
- **Only the top two are read.** A third method could pass both. This is not looked for, so changes may be missed.
- **It counts no false winners.** That needs the methods' real groups and shuffled labels.
- **It speaks only of papers that the strings find, in English, with one of the scores of part 4, and with a web page that can be read.** A paper that nobody can compute may differ from the others.
- **It does not say which method is best**, and it proves nothing about the driving pools.

**Nothing is published about a named paper before its numbers were checked against its code or text, and Jerry has agreed.** This repository is public, so the list, the forms, the settled file and the output of `--table` stay out of it until then. In their place, each time a file is closed, its SHA-256 fingerprint is committed. A short list could be guessed by trying likely lists. So a line with 32 random characters is added to each file before its fingerprint is taken, and that line stays private with the file. The file with the name of the example has such a line too. The report that is committed first holds only counts and words, without a title, a printed score or a mark by which a paper can be found. Before a named result is published, its authors should have a chance to answer. Writing to them is Jerry's decision.

## Review

**What came before this lock,** all on 2026-12-28 and all before any search: a draft (20:05), a first critic, a first lock (20:45) and a second critic. Neither critic opened a paper. The three commits are `b2184a4b`, `1035bf76` and `cfb41beb`. They are not published, because they name the example paper. They are kept on a local branch.

The first critic's 17 necessary points went into the first lock. **The second critic** recomputed the formulas and found them right. The faults lay in the steps around them. Every point is taken. A rule was changed only for a reason that holds for every answer, and the last column says which way the words move. No word is easier to get because of a hoped answer.

| Point | What changed | Reason | Which way the words move |
|---|---|---|---|
| 1. One pair of versions with unsaid overlap stopped the audit | Only a sure gap stops it. The other kinds are counted | A missing number says nothing about the program | None changes. Words can be read at all |
| 2. A change in every reading was reached by luck | A margin of 2 standard errors of luck on both printed rates | A printed rate is no long-run average | Fewer `the order changes in X`, more `depends` and `cannot tell` |
| 3. The highest own match was too low | For averages it is the printed score. For rates each find uses up a returned group | Two made-up cases with a false word | For averages the order in every reading is always `no`. For rates fewer `yes` |
| 3, found in this repair. The lowest own match of a rate was too high if the known groups are separate | The found members leave the pool, so the others are more common in what is left | The same kind of fault at the other end. The old end is wrong in 2 of the 250 made-up cases of the test, the new one in none | Fewer `yes` for the order in every reading |
| 4. Which number was missing decided the word | A paper without a computed comparison is `open` in all words | The kind of a missing number says nothing about the levels | Fewer `common`, `not common` and `leaves the order`, more `cannot tell` |
| 5. The program guessed at entries that it did not know | `entries.py` refuses them. `strict` that is not said is taken both ways, `covers` that is not said counts as false | A guess is no measurement | In both directions: some guesses made `yes` and most made `no` |
| 6a, 6f. Known size missing | It starts at the errors in the group, and class ranges work | Smaller sizes are impossible | Fewer `open` |
| 6b. A number was asked for that is not needed | It is asked for only if the arithmetic uses it | It cannot change the level | Fewer comparisons without a computation |
| 6c. The coverage line was dropped | Both lines count | It broke the rule of the paper | From four times `no` to what the levels say |
| 6d. A random row without its number of groups | Only the row is dropped | The row is a check and no part of the comparison | Fewer comparisons without a computation |
| 6e. Equal one-to-one lists | Equal lists have equal levels | Part 5 already said so | From `open` to `no` |
| Found in this repair. Ten places in nested groups were dealt as separate | They count as unknown overlap | The ten places can be the same samples | From `yes` or `no` to `open` |
| Found in this repair. The direction of the returned groups, with known groups of unsaid overlap | Lists of one size in one pool are equal | Both methods share the known groups | From `open` to `no` |
| 7. Text and program disagreed on `common only through the choice of samples` | The text now asks for ten decided papers in every reading | The program had the stricter rule | None. The text follows the program |
| 8. One pool was only the larger pool | Both pools are read, and they must agree | A rare known group makes the gap vanish by construction | Fewer `common only through the choice of samples`, more `cannot tell`, and `common` if both pools say `yes` |
| Found in this repair. A number that only reading 3 needs, or groups that do not fit into the other pool, dropped the whole comparison | That reading is `open`, and the main one stays | A further reading must not remove the main one | Fewer comparisons without a computation |
| 9. The reader text did not exist | It exists and is fixed by its fingerprint. All eight unclear entries have one reading now | A reader who sees what an entry does can steer | None by itself |
| 10. Older papers would have fallen out | Four sources in a fixed order | A missing web version says nothing about a paper | None by itself. More older papers are in |
| 11. No answer without a level | The plain counts of part 6 | They answer the first half of the question for papers that print little | None. They are added |

The critic's other ten points are taken as well: `no` that is built in is counted and cannot alone carry "the fault is mostly ours"; unsaid overlap read as separate always stands beside the main words, with one fixed sentence; separate groups with too few samples are counted; a random row must be narrow to test anything; an average over a span can say `no`; the order has a count for the pool alone; the higher level is counted by paper; default values in the authors' own script count; the counts of each score family stand before its word; and the six made-up cases of the printed share of errors are in the test.

**Where the plan differs from what a critic asked for:**

| Point | What the plan does instead, and why |
|---|---|
| The reader file should be committed | Its fingerprint is committed and the file stays out until the report. A reader who can open this repository would find the made-up papers beside it. The fingerprint fixes the text just as well |
| The highest own match of a rate: the largest f/F for one whole number f | The same formula, but mixtures of two values are allowed, since a printed rate can be the mean of several runs. This end is higher, so it makes a sure change harder |
| First critic: half of the drawn comparisons must be computed | Comparisons that cannot be computed count as `open` instead. One computed comparison out of twelve then leaves the paper open, and seven clear `no` out of twelve still count |
| First critic: two more shapes of input | Released files that show sample by sample how groups overlap, and one-to-one matches, are not simulated. They get the limits of part 4. This is simpler and can only turn a word into `open` |
| First critic: try the strings before the lock | Not done, since this step was not allowed to search. The first step of the search does it, without a title, and writes it down |
| First critic: search for earlier work on the own match | Not done here for the same reason. It is described as a range and gets no name as a method. The search is due before the report is written, and so is Jerry's view of the new idea |

**What a further critic should know.** The words about levels will probably stay silent, and the rules that make them silent are kept on purpose. The low end for unsaid overlap is the main one. In the second critic's made-up fields, reading unsaid overlap as separate decided 427 papers instead of 226, and 4 of the 427 wrongly. So it stands beside the main words and not in their place.

## Files, cost and order

- `results/h21/d68-chance-audit/chance_level.py`: the formulas of part 4 and the two ends of part 5. It opens no file.
- `results/h21/d68-chance-audit/entries.py`: what each entry of a form may hold.
- `results/h21/d68-chance-audit/comparisons.py`: from one settled form to the four words of one comparison.
- `results/h21/d68-chance-audit/read_forms.py`: from the settled forms to all counts and words of part 6. It was finished with this plan, so nothing between the forms and the words is left to choose.
- `results/h21/d68-chance-audit/controls.json`: the nine made-up papers, with their text, their correct form and the words that must come out.
- `tests/test_d68_chance_level.py`: the formulas equal a full count of all deals for 200 random lists in pools of up to nine and for lists in a pool of ten, in both directions of the match. They agree with 200,000 random deals in a pool of 200. The limits hold for lists that overlap and for one-to-one matches. The two ends of the own match hold on 250 made-up cases with known finds. The forms of the second critic come out as they must. Every rule of parts 3 to 6 that gives a word is read at its limits.
- Later: the settled forms (private), the program's output, and `report.md`.

**Cost.** Public web pages, no account and no computing time on the cluster. Measured on this laptop with one process: 0.1 s for precision at 10 with 16 groups in a pool of 5,000, 4 s for 100 groups of up to 900 samples in a pool of 50,000, 2 s for limits without sizes in a pool of 5,000 and 40 s in a pool of 50,000. Both ends of the own match take 0.5 s for 50 known and 100 returned groups. A comparison with a range takes up to 50 times as long. The time for reading depends on the number of papers, which is not known.

**Order.** Run the strings for their counts, repair signs, then list, shuffle and screen. Close the list. Fill, close and settle the forms. Run the program once. Write the report. A second reader checks the report before any sentence of a paper uses it.
