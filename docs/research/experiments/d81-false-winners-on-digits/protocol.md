# D81: does the interval rule name false winners on public data outside driving? A first look at handwritten digits

**Planned after the counts on driving data were known, and before any count on digits.** Written 2026-12-31, begun at 02:02 PST, and committed alone, before any D81 program exists. **A critic repaired it on the same day, still before any program and any rate** (dated list at the end). It answers a part of concern 538 of review r73 (`results/h21/review-20261229-r73.md`, sections 5 and 8): "Nobody has shown the rule's false winners on public data outside driving". No driving data is opened, so this is no look at H28's drives, H29's drives stay closed, and no locked word changes.

**Three limits that stand here, in the report and in the paper:**

1. **One small data set.** It can show that the problem is not special to driving. It cannot show how common the problem is.
2. **The group makers are written by us,** in the manner of common families. They are not the published programs, and no result here is a result about a published method.
3. **Step 10 of review r73 stays open, whatever comes out.** It asks for at least three published methods on several data sets. That needs a download and another machine, and so it needs Jerry.

## 1. Words and question

- A **failure** is an image that a simple classifier names wrongly. The failures of one classifier are a **pool**.
- The **type** of a failure is its true digit. A type **counts** if at least 5 of its images are failures. The paper also asks that a type fails 1.5 times as often as its twin routes. Digits have no twins, so that part falls away.
- A **maker** is a method that sorts the failures into **groups** and returns them as a ranked **list**. Only the first ten different groups count.
- The **form** of a list is how its groups lie to each other. **Separate:** no image is in two groups. **Nested:** two groups share nothing, or one lies inside the other. **Overlapping:** two groups can share a part.
- The **Jaccard overlap** of two sets is the size of what they share over the size of both together.
- The **score** of a list says how well its groups meet the types (section 4). A **lead** is one maker's score minus another's.
- The **interval rule** draws the images 2,000 times again, takes the middle 95% of the leads, and **names a winner** if this interval lies wholly above or wholly below 0.
- A **shuffle** deals the types to the failures at random. One shuffle with one use of the rule is a **try**. A winner in a try is a **false winner**. The **rate** is the share of tries with a winner, in either direction. A fair rule has a rate of about 5%.
- The **chance level** of a maker is its mean score over many shuffles.

**Question.** Real lists of groups stay as they are, and the digits are dealt to the failures at random. How often does the paper's rule still name one of two makers the winner?

**What was known.** On driving data (H28's drives, D74) the rule named a winner far too often with lists of different form: 89 to 460 of 1,000 tries with both lists shuffled, and 48 to 301 with the types shuffled. The second count is the nearer one to ours (section 5). With two separate lists it was 0 to 29 and 2 to 48, with two nested ones 26 to 130 and 0 to 46. D74 also found intervals that are 1.2 to 1.6 times as wide as the leads scatter when no list knows anything. The guesses in section 9 lean on this.

## 2. The failures

**Data.** `sklearn.datasets.load_digits` in the installed scikit-learn 1.9.0: 1,797 images of 8 by 8 pixels, ten digits. Every pixel is divided by 16, for the classifiers and for the makers, and kept as a 64-bit number. Images carry the numbers 0 to 1,796 in the order of the file. No other data set is used, and nothing is downloaded.

**Judging.** Cross-validation in five parts, `StratifiedKFold(n_splits=5, shuffle=True, random_state=0)`. Each image is judged once, by a model that was fitted on the other four parts and did not see it. Its answer is `predict`.

**How the classifiers were chosen.** The rule was written into a file before the look at sizes. Six simple classifiers were candidates, with scikit-learn's own settings (logistic regression with `max_iter=5000`). The three that were taken are `GaussianNB()`, `MultinomialNB()` and `LinearDiscriminantAnalysis()`. A candidate is usable with 60 to 400 failures (about the range of our driving pools) and at least 5 digits that count. Of the usable ones the rule takes the one with the fewest failures, the one with the most, and of the rest the one nearest to the geometric mean of these two numbers, measured in the logarithm.

**The look at sizes, the only one.** One run at 02:05 PST. It printed the number of images of each digit and this table, and nothing else about the data:

| Candidate | Failures | Wrong images of digit 0, 1, ... 9 | Digits that count | Taken |
|---|---:|---|---:|---|
| Gaussian naive Bayes | 268 | 2, 30, 62, 39, 28, 14, 4, 3, 26, 60 | 7 | **yes, pool 0** (most) |
| Multinomial naive Bayes | 174 | 3, 43, 19, 23, 8, 26, 4, 2, 24, 22 | 7 | **yes, pool 1** (middle) |
| Linear discriminant analysis | 88 | 1, 13, 7, 12, 8, 8, 3, 5, 17, 14 | 8 | **yes, pool 2** (fewest) |
| Nearest centroid | 183 | 1, 40, 22, 24, 13, 22, 6, 3, 30, 22 | 8 | no |
| Ridge classifier | 117 | 2, 13, 6, 14, 10, 5, 6, 4, 37, 20 | 8 | no |
| Logistic regression | 55 | 1, 5, 3, 11, 6, 5, 4, 2, 11, 7 | 6 | no, too few failures |

- The geometric mean is 153.6. In the logarithm 174 is 0.125 away, 183 is 0.175 and 117 is 0.272 away.
- **The rule took two kinds of naive Bayes.** Nearest centroid would have been more different. The rule stays, because changing it after the look would be a free choice.
- Failures of a digit that does not count (9, 9 and 4 images) stay in the pool and in the lists, and belong to no type. The paper does the same with its other failures.
- **The critic wrote the judging again from this text** and got the three taken rows to the last number. No maker was run for that.
- **These pools are larger than the driving pools in the unit that matters.** The range of 60 to 400 was set beside failing drives. But the paper draws route pairs, and the four driving pools where it counts false winners have 16 to 40 failing ones. Here 88 to 268 failures are drawn one by one. More units give narrower intervals, and then a difference between two chance levels is seen more often. **So the size of a rate on digits may not be compared with a rate on driving data.**
- The three pools come from the same images, and many images will be in two or three of them. **They are not three data sets.** The report prints how many images each two pools share.

A second run used random numbers only, no digit image. It checked that the library calls below exist, that two k-means runs with one seed agree, and the count limits of section 6. No maker was run on a digit image, no list was built, and no score, lead, interval or rate was computed.

## 3. The group makers

### What a maker is given

| Given | What it is |
|---|---|
| **X** | The 64 pixel values of each failing image, divided by 16. Rows in the order of the image number |
| **c, the sureness** | One number for each failing image: how sure the model was of its wrong answer. The model that judged the image gives each digit a score (`predict_joint_log_proba` for the two naive Bayes, `decision_function` for the third). Take the highest score minus the second highest. Then c = `scipy.stats.rankdata(difference, method="average") / n`, with n the number of failures in the pool |

**No maker is given** the true digit, the wrong answer, the scores of single digits, which digits count, or how many types there are. The makers are functions of X and c alone (makers 1, 2 and 6 of X alone, maker 7 of c alone).

**Three ways in which a digit still touches a list:**

- An image is a failure because the answer is not the true digit. So the choice of images uses the digit. That is the same for every maker, and driving pools are chosen in the same way.
- Pixels show the digit. That is the signal which a maker may find, and only the real comparison (section 7) has it.
- Ties are broken by image number, and the order of the file does say something about the digit: it opens with 0, 1, 2 to 9, three times over. The tie rule asks only which number is lower and never uses the last figure, so this can touch ties only. K-means takes its starting points by row, with a fixed seed. This too can only touch the real comparison.

None of the three matters for the false-winner count, because there the types are dealt at random.

### Five makers that give the word

| No. | Maker | Form | Groups | Order of the list |
|---:|---|---|---|---|
| 1 | **Clusters:** images with like pixels go together | separate | `KMeans(n_clusters=10, n_init=10, random_state=0)` on X | largest first |
| 2 | **Cluster tree:** clusters at several sizes at once | nested | `scipy.cluster.hierarchy.linkage(X, method="ward")`, cut by `fcluster(..., criterion="maxclust")` into 2, 3 and 5, then 6, 7 and so on until ten different groups are listed | by cut, largest first within a cut |
| 3 | **Decision tree, cut once:** its end groups (leaves) | separate | `DecisionTreeRegressor(max_leaf_nodes=10, min_samples_leaf=5, random_state=0)`, fitted on X to predict c, leaves by `apply` | largest first |
| 4 | **Decision tree, all nodes:** every group of the same tree but the whole pool | nested | the same fitted tree, all nodes but the root (`decision_path`) | largest first |
| 5 | **Conditions:** one simple condition, or two at once | overlapping | see below | by strength |

- **Maker 2** uses the cuts of the paper's own trees (Section 3 of the paper). The paper first reduces its signals to 32 numbers. Here the pixels go in as they are.
- **Maker 3 and maker 4** ask which pixels tell where the model is sure of its wrong answer. A tree could also be asked to tell failures from good answers, but these makers see failures only.
- **Maker 5.** The image (`X.reshape(-1, 8, 8)`) is cut into 16 blocks of 2 by 2 pixels that do not overlap, and each block gets its mean. A block is **dark** in an image if its mean is above the median (`numpy.median`) of that block over the pool, and else **light**. That gives 32 single conditions and 480 pairs of conditions on two different blocks. Groups with fewer than 5 images, and groups with all images of the pool, are dropped. The **strength** of a group is (mean c inside - mean c outside) x sqrt(images inside x images outside / n), rounded to nine decimals. The highest strength comes first. So the list opens with large groups where the model is most sure of its wrong answers.

**Equal places.** Where two groups have equal size (or equal strength), the larger one goes first, and then the one whose sorted image numbers come first in dictionary order (compared number by number, as Python compares two lists of whole numbers). Every list then drops repeated groups, keeps the first place of each, and keeps the first ten. This is done once, on the full pool. Two groups that differ there and hold the same images in one draw both stay. A list can have fewer than ten groups if a tree finds no more splits. The score allows for that, as in the paper.

**Where the families are common.** Clustering, trees and searches over simple conditions are three usual ways to look for such groups. By the repository's literature review (`upstream-99p/docs/LITERATURE_REVIEW.md`, not checked again for this plan), George (`sohoni2020george`) clusters a classifier's features, and SliceLine (`sagadeeva2021sliceline`) searches over conditions on structured data. Our makers copy neither program and may not be called by those names.

### Two makers for a check only

| No. | Maker | Form | Groups |
|---:|---|---|---|
| 6 | **Slices by ink** | separate | failures sorted by the sum of X, highest first, equal ones by lower image number, cut into ten by `numpy.array_split` |
| 7 | **Slices by sureness** | separate | the same with c |

Both lists keep the order of the cut and have **the same ten sizes** (27 and 26, 18 and 17, 9 and 8 images on the three pools). They serve section 8 only and never the word.

### The pairs

- **Eight pairs of different form. They give the word.** Four are separate against nested (1-2, 1-4, 2-3, 3-4), two are separate against overlapping (1-5, 3-5), and two are nested against overlapping (2-5, 4-5). In 3-4 both lists come from one tree and one signal, so only the way of listing its groups differs.
- **Two pairs of the same form but not of the same sizes:** 1-3 and 2-4. They have no part in the word, but their counts go into the paper beside it (section 9).
- **Pairs of the same form and the same sizes:** 6-7, and each of makers 1 to 5 against its **twin**. A twin is the maker's own list with every failing image replaced by another one at random, drawn anew in every try. Sizes, overlaps and order are the same by construction, so the two chance levels are exactly equal.

The lead is always the maker with the smaller number minus the other (maker minus twin).

**The eight pairs were picked where we expect the fault,** because D74 had found it between lists of different form. So "four of eight" is not a share of all comparisons that people make, and it may not be written as one. The bar can also be met by the four pairs of separate against nested lists alone, which is one contrast and not four findings. If every pair that starts above 5%, on every pool, is of that kind, the paper writes "separate against nested lists" in place of "lists of different form".

## 4. The rule

**The score is the paper's locked one,** the *rank-averaged best match* (`rank_averaged` in `results/h21/rescore-final/score_views.py`). For one type and each k from 1 to 10, take the best Jaccard overlap of the type's failures with any of the first k groups. Average the ten values, then average over the types that count.

**The simpler score is counted beside it:** the best overlap among the first ten groups, whatever their order, then the mean over types (`top10` in the same file). **The word comes from the paper's score.** If the simpler score gives another word, the same sentence says so, in the report and in the paper.

**What is drawn again.** Digits have no route pairs, so single images are drawn. As in the paper, everything that was judged is drawn and not the failures alone: 1,797 images out of 1,797, with replacement, 2,000 times. An image counts as often as it was drawn: the shared part is the sum of these counts over the images in both sets, and both together is the sum over the images in either set. If neither set has a drawn image, the overlap is 0. So a type with no image in a draw scores 0 for both makers, and it still counts in the mean. Groups and types stay fixed.

- `picks = numpy.random.default_rng([81, pool, 0]).integers(0, 1797, size=(2000, 1797))`. All makers, pairs and tries of a pool, and the real comparison, share these draws. The full pool (every image once) gives the score and the lead that are printed. It is not one of the 2,000 draws.
- The interval is `numpy.percentile` at 2.5 and 97.5 over the 2,000 leads. The rule names the first maker if the lower end is above 0.000000000001, and the second if the upper end is below minus that number.
- **The same unit is drawn and dealt.** The draw takes single images, and the shuffle of section 5 deals types to single images. One thing differs: a draw lets the number of failures move (268 give or take about 15) and with it the size of each type, and the shuffle holds both fixed. This movement hits both lists of a pair together.
- **What single images leave out.** The description file says that 13 people wrote the images of this test set. The data does not say who wrote which image. Images by one person may fail together, and this interval ignores it. That can make the interval of the real comparison too narrow. It cannot touch the shuffled tries, where the types are dealt image by image.

**A small example, worked by hand,** and checked against the locked file. Eight failures 0 to 7. Type A is {0, 1, 2}, type B is {3, 4}, and 5, 6 and 7 have no type that counts. List S is {0, 1, 3}, {2, 4}, {5, 6, 7}. List N is {0, 1, 2, 3, 4, 5}, {0, 1, 2}, {6, 7}.

| | Type A | Type B | Paper's score | Simpler score |
|---|---|---|---:|---:|
| S, full pool | 2/4 at k = 1 and never better: 0.5 | 1/4, then 1/3 nine times: 0.325 | 0.4125 | 0.416667 |
| N, full pool | 3/6, then 1 nine times: 0.95 | 2/6 ten times: 0.333333 | 0.641667 | 0.666667 |
| S, one draw | 2/3 ten times: 0.666667 | not drawn: 0 | 0.333333 | 0.333333 |
| N, one draw | 3/4, then 1 nine times: 0.975 | not drawn: 0 | 0.4875 | 0.5 |

In the draw, image 0 came twice, images 2, 5 and 6 once, and 1, 3, 4 and 7 not at all. So type A weighs 3. A list with three groups keeps its best value from k = 3 on. In a draw that holds image 6 alone, every score is 0. The lead S minus N is -0.229167 on the full pool and -0.154167 in the draw.

**The habit of naming the higher score.** If a table has no interval, a reader takes the higher number. With a smallest gap this habit cannot be stated without a free choice, because no size of gap is given by the data or by the paper's rule. **So no gap is fixed and no rate is counted for one.** Without a gap the habit names somebody in every try that is not a tie, by definition. What can be counted without a choice is printed for each pair of different makers: in how many of the 10,000 shuffles of section 7 the maker with the higher chance level also has the higher score (even makers: half), the number of ties (a difference below 0.000000000001), and the median and the 95th percentile of the size of the lead. There a reader can look up their own gap. None of this gives a word.

## 5. The shuffle

**2,000 tries for each pool and each pair,** t = 0 to 1,999. The pool is 0, 1 or 2 as in section 2. In try t, `order = numpy.random.default_rng([81, pool, 1, t]).permutation(n)`, and failure i (in the order of the image numbers) gets the type of failure `order[i]`. Failures of digits that do not count keep their number too. One shuffle serves all makers in a try. For the twins, `numpy.random.default_rng([81, pool, 2, t])` draws one permutation for each of makers 1 to 5, in this order, and in the twin failure i is replaced by failure `permutation[i]`.

**What it keeps:** every real group with its size, its overlaps and its place in the list. How far two makers agree with each other. The number of types and the number of failures of each. The 2,000 draws.

**What it breaks:** every link between a digit and an image, and so between a digit and a group. Images that get the same digit need not look alike any more. **After the shuffle no maker knows anything about types, so every winner is false by construction,** if a winner is read as "finds the types better".

**In the paper's words** this is the count "shuffled types", since the real lists stay. On driving data that count is not clean, because a list can follow roads and drives of one road share a type. Here the types are dealt image by image, so nothing of that kind is left, and it is a count without any signal.

### Is the outcome fixed before the run?

In part. The report and the paper say so.

- **The direction can be foreseen where one list opens with large groups and the other does not.** Take made-up sizes on pool 0 and a type of 37 failures, the mean size there. A group with half of the pool (134 images) shares about 18.5 images with it by luck alone, and both together hold about 152.5. That is an overlap of about 0.12. A group with a tenth of the pool (27 images) shares about 3.7 of about 60, so 0.06. The best of ten small groups climbs by luck and closes a part of the gap. So nested lists will probably score higher than separate ones without knowing anything.
- **With enough failures such a pair is named in nearly every try.** More failures make the interval narrower, and the difference stays. So a high rate on a large pool says that two lists differ in chance level and that the pool is large enough to see it. A reader may call that arithmetic, and it is. The fault is that the rule's words, "ranks above", hide it.
- **What is open:** how large the rate is for such lists with 88 to 268 failures. No group size on the digits was looked at, and no chance level was computed. The answer is most open for the two pairs of one form (1-3 and 2-4), for nested against overlapping lists (2-5 and 4-5), and for all pairs on pool 2, where the intervals are widest.
- **Printed for that reason:** the pairs on each pool where the rule names the same maker in 1,900 or more of the 2,000 tries, under the name `nearly always`. For them the sizes and the form of the lists settle the winner, and not the luck of a shuffle. They count for the word like the others.

### Is 5% the right line?

It is what the rule promises: one 95% interval for one lead. The types are not separate tests. They are averaged inside one number, and each draw moves all of them together, so types that hang together do not raise the line. Groups that stay fixed do not raise it either. The shuffle asks about these fixed lists, and the paper's interval holds its lists fixed too. But a rule that promises 5% need not give 5%:

**Where a rule can differ from 5% here:**

1. **The true lead need not be 0.** Lists of different form can have different chance levels. Then "these two scores differ" is true, and a perfect test of that sentence would say so more often than in 5% of tries. The winner is false all the same, because the difference says nothing about finding types. This is the fault that we count. It lies in what the score rewards and not in the drawing.
2. **The interval is only about right.** The best of ten overlaps moves up when some images are drawn twice, the smallest pool has types with 5 to 17 failures, and D74 found intervals that are too wide without a signal. So even two lists with equal chance levels need not give 5%. The rate can be far below. Then 5% is a hard line for the word and not a soft one. The twins of section 8 measure this. If one of them gives more than 150 winners, a part of every rate is the rule's own fault and not that of the form, and the paper says so (section 8, `too many`).
3. **All tries of a pool share one set of failures, lists and draws.** The exact interval of a rate covers the luck of the shuffles and nothing else. Other images, other lists or other draws could give another rate.

## 6. The word

For each pool and each of the eight pairs of different form: the rate with its exact 95% interval, `scipy.stats.binomtest(count, 2000).proportion_ci(0.95, method="exact")`.

| Word | When |
|---|---|
| **`shown on one public data set outside driving`** | on **every** one of the three pools the interval of the rate starts above 5% (121 of 2,000 tries or more) for **at least four of the eight pairs** |
| **`not shown`** | in every other case |
| `not measured` | the gate of section 10 stops the study |

- 120 of 2,000 gives 5.00% to 7.13% and does not count (its lower end, not rounded, is below 5%). 121 gives 5.05% to 7.19%. 80 gives 3.18% to 4.95%, which ends below 5%, and 81 does not.
- With a true rate of 5% a pair reaches 121 in 2% of cases, with 6% in 48%, with 7% in 96%.
- **Always printed beside the word:** for each pool the number of the eight pairs that start above 5%, the number that end at or below 5% (80 or fewer), the lowest and the highest rate, the pairs that start above 5% on all three pools, the `nearly always` pairs, and the same by the simpler score. After that the six counts of the pairs of one form (1-3 and 2-4), and how many of them start above 5%.
- The simpler score's word uses the same tries, draws and bar. Section 8 uses the paper's score only. The counts by the simpler score are printed for it, without a word.
- Rates are printed as counts of 2,000, or in percent with two decimals, which is exact.
- Printed for every pair, without a word: tries that name the first maker and the second, the mean lead (the lead on the full pool, averaged over the tries), the mean half width of the interval (upper end minus lower end, halved), and that mean half width divided by 1.96 times the spread (`numpy.std`) of the leads over the tries. Above 1 the interval is wider than the leads scatter.
- Tries are not added after a look. No pair, pool or maker is taken out after a look.

## 7. The real comparison

The digits are not shuffled. For the ten pairs of makers 1 to 5 on each pool, the report prints:

1. both real scores, both chance levels, the real lead with its interval, and whom the rule names;
2. **where the real lead stands among shuffled ones.** 10,000 further shuffles come from one generator, `numpy.random.default_rng([81, pool, 3])`, which draws `permutation(n)` 10,000 times. Only scores are computed there. The deal is that of section 5. Printed: the mean and the middle 95% of the shuffled leads (`numpy.percentile` at 2.5 and 97.5; a lead on an end is inside), and the share (shuffled leads at or above the real one, plus 1) / 10,001. If the real lead is below 0, the pair is turned round first. A difference below 0.000000000001 counts as equal.

Each pair gets one of four readings: the rule names a winner or not, and the real lead lies inside or outside the middle 95% of the shuffled leads. The report counts the four over all 30 pairs. **The case that matters is "named, but inside":** there the rule calls a winner on a lead that lists without knowledge give too.

**What it does not say.** A real lead outside the shuffled ones shows that the lead is not what lists without knowledge give. It does not show that the winner knows more. Both makers may know the digits, and then the shuffled leads are not the right yardstick. The 30 leads overlap, nothing is corrected for their number, and no word comes from them.

## 8. The mechanism check, which can fail

**The idea.** False winners come where the two lists have different chance levels, because of their form and sizes, and not because the rule fails everywhere.

**Part A: does the rate go with the difference in chance level?** This is close to arithmetic: a rule that asks whether a lead is large beside its interval will name more winners where the mean lead is larger. The part can fail if the widths of the intervals differ much between pairs. So a pass is weak support, and part B is the harder half. For each pool, over the ten pairs of makers 1 to 5:

- x = the size of the difference between the two chance levels, from the 10,000 shuffles of section 7, which are not the tries of the rate;
- y = the rate from the 2,000 tries;
- the rank correlation of x and y (`scipy.stats.spearmanr`, 1 if both rise together in the same order);
- the **direction share:** of all winners in the pairs that start above 5%, the part that names the maker with the higher chance level. If the rank correlation has no value, because all rates or all differences are equal, it counts as below 0.6.

| Word for part A | When |
|---|---|
| `goes with the chance level` | on every pool the rank correlation is 0.6 or more **and** the direction share is 80% or more |
| `no reading` | a pool has no pair of the ten that starts above 5%, so there is nothing to explain |
| `not shown to go with it` | in every other case |

**Part B: is the rate near 5% if form and sizes are the same?** Six counts on each pool: maker 6 against 7, and makers 1 to 5 against their twins. **Near 5% means 2.5% to 7.5%, so 50 to 150 of 2,000 tries.** A true rate of 5% lands there practically always, one of 3% in 92% of cases, and one of 2% in 7%.

| Word for part B | When |
|---|---|
| `near 5%` | all 18 counts lie in 50 to 150 |
| `too many` | at least one count is above 150 |
| `too few` | none is above 150 and at least one is below 50 |

**How to read both, fixed now:**

| A | B | What may be said |
|---|---|---|
| `goes with the chance level` | `near 5%` | The false winners go with the difference in chance level, and with equal lists the rule is about right |
| `goes with the chance level` | `too few` | The false winners go with the difference in chance level. With equal lists the rule names fewer than a fair one. So it is too careful there, and not right. "Its interval is too wide" may be added only if the printed half width divided by 1.96 times the spread is above 1 for every count below 50 |
| any | `too many` | Unequal lists are not the whole reason. Equal lists alone do not make the rule safe |
| `not shown to go with it` or `no reading` | `near 5%` or `too few` | What moves the rate from pair to pair was not found. The rates stand without a reason |

**What this check is not.** Ten pairs of five makers are not ten independent points, so no p-value is given. Form and sizes change together with everything else about a maker. So "goes with" is the strongest word, and "is caused by" may not be used. A list and its twin agree only by luck, while two real makers often agree, so a twin's rate is no forecast for a real pair with equal chance levels. No corrected rule is built or proposed here. That is a new concept, and Jerry's questions come first (step 11 of review r73).

## 9. What the paper says for every outcome, and the guesses

The mock paper is changed by the main session and not by this experiment. The sentence goes into Section 4.1, where the paper now says "None of this has run outside driving or on Finding 2's three test pools". Only the first half of that sentence goes. The second half stays true. A table can stand in Appendix E. **A bad outcome gets the same place and the same length as a good one.** Every version names the data set, says that we wrote the group makers, says that it is one small data set, and carries the paper's mark "post hoc", because the study was planned after the driving counts were known. Rates are printed in percent or "of 2,000 tries" and are never mixed with counts of 200 or 1,000.

**Read the table from the top.** The first two rows that say `not shown` can hold together, for example if one pool has four pairs above and four at or below 5%, and the other two have none above and at least four at or below. Then the sentence of the first is used, and the limit on the abstract from the second holds as well.

| Outcome | What the paper then says |
|---|---|
| `shown on one public data set outside driving` | On one public data set outside driving, scikit-learn's handwritten digits, with the digits shuffled and group makers that we wrote, the rule names a winner in *a* to *b* percent of 2,000 tries for eight pairs of lists of different form (lowest and highest of all 24 counts), where a fair rule would in 5. The 95% interval of the rate starts above 5% for *x*, *y* and *z* of the eight pairs on three classifiers, and ends at or below 5% for *u*, *v* and *w*. So false winners of this kind are not special to our driving data. One small data set cannot say how common they are. *The abstract may get one clause at most, and that clause names the data set and says that we wrote the makers* |
| `not shown`, and one or two pools meet the bar | The same numbers for all three pools, then: this was not shown by the bar that we had set, because it failed on *which pool*. No sentence may name only the pools that meet the bar |
| `not shown`, and on every pool at least four of the eight pairs end at or below 5% | On handwritten digits the rule named no more false winners than a fair one for at least half of the pairs. So the false winners may belong to our lists and pools. **The abstract, the introduction and the discussion may then speak of false winners on our driving pools and our made-up ones only,** and the paper says so next to its first use of the finding |
| `not shown`, any other case | The numbers, and: on digits we could not show it. The limits say that the finding rests on driving data and made-up pools only |
| **Beside every measured outcome,** in Appendix E | (a) We picked the eight pairs where we expected the fault. (b) The six counts for two lists of one form, lowest to highest, and how many start above 5%. (c) The 18 counts for lists of equal form and sizes, lowest to highest. (d) How many counts are `nearly always`, and that lists of different form can be expected to score apart by chance. (e) These pools have 88 to 268 failures that are drawn one by one and the four driving pools of the paper's count 16 to 40 failing pairs, so the sizes of the rates may not be compared |
| The simpler score gives the other word | Both words in one sentence |
| `not measured` | Nothing but the reason, in the report. The paper's sentence stays as it is |
| The real comparison has pairs "named, but inside" | Their number of 30, as an example of what the rule can do in a real table. No maker is called better or worse |
| Part A and part B | Only the sentence of the table in section 8 |

**After any outcome** concern 538 reads "a first look on one small data set, still open", and step 10 of review r73 stays on the list for Jerry. The word "common" may not be used. D81 puts no question to a driving pool, so it is none of the paper's counted post hoc checks and no look at H28's drives.

**Guesses, written before anybody looked** (rates in percent for pools 0, 1 and 2, with 268, 174 and 88 failures):

| Count | Pool 0 | Pool 1 | Pool 2 |
|---|---:|---:|---:|
| 1-2, clusters against cluster tree | 25 | 20 | 8 |
| 1-4, clusters against all nodes | 25 | 20 | 8 |
| 1-5, clusters against conditions | 25 | 20 | 10 |
| 2-3, cluster tree against leaves | 25 | 20 | 8 |
| 3-4, leaves against all nodes | 20 | 15 | 6 |
| 3-5, leaves against conditions | 20 | 15 | 8 |
| 2-5, cluster tree against conditions | 10 | 8 | 6 |
| 4-5, all nodes against conditions | 10 | 8 | 6 |
| 1-3, two separate lists | 2 | 2 | 2 |
| 2-4, two nested lists | 5 | 4 | 4 |
| 6-7, equal slices | 1 | 1 | 1 |
| Makers 1 and 3 against their twins | 1 | 1 | 1 |
| Makers 2 and 4 against their twins | 3 | 3 | 3 |
| Maker 5 against its twin | 4 | 4 | 4 |
| Pairs of eight that start above 5% | 8 | 7 | 4 |
| Rank correlation of part A | 0.8 | 0.7 | 0.5 |
| Direction share | 97 | 95 | 85 |

- **The word:** `shown` 40%, `not shown` 60%. The smallest pool is the danger. There the groups of a separate list are about as large as the types, and that lifts its chance level toward that of a nested list.
- The simpler score gives the same word: 70%.
- Part A: `goes with the chance level` 40%. Part B: `too few` 80%, `near 5%` 10%, `too many` 10%.
- Real comparison: the rule names a winner in 18 of 30 pairs, 22 real leads lie outside the middle 95% of the shuffled ones, and 2 are "named, but inside". Maker 1 has the highest real score on all three pools: 60%.
- The higher score belongs to the maker with the higher chance level in 80% of shuffles or more, for at least four of the eight pairs on pool 0: 75%.

**A second guess, by the critic,** from the arithmetic in section 5 and a rough width worked out by hand: separate against nested lists 30 to 60 on pool 0, 20 to 40 on pool 1 and 4 to 12 on pool 2. The word: `shown` 45%. If it fails, pool 2 is the reason (90%).

## 10. The gate, before any count is read

The part `check` runs first and writes a file with the program's SHA-256. Later parts refuse to run without it. "Stop" means that nothing further runs, the cause is searched, and a dated note says what it was. An error in the program is repaired and the whole gate runs again. If the program does what this plan says and a line still fails, the study ends with `not measured`. No maker is changed to pass the gate.

| Line | What must hold | If not |
|---|---|---|
| a | The data has 1,797 images and the failures by digit are those of section 2. Each image is judged once, by a model whose fitting images do not hold it | stop |
| b | Lists of makers 1, 3, 6 and 7 are separate and hold every failure. Lists of makers 2 and 4 are nested. Lists 6 and 7 have the same sizes in the same order. Every list has one to ten different groups | stop |
| b2 | Maker 5 has two groups that share a part and do not lie one inside the other. Its recipe does not promise this | no stop. The report says on which pool its list is not overlapping, and its pairs still count |
| c | The makers' functions take X and c only. Built twice, each list is the same | stop |
| d | On 5 shuffles from a test stream, `numpy.random.default_rng([8100, pool, 1, t])`, the fast scorer gives both scores of `run_unit_scores` in `results/h21/rescore-final/score_views.py` to 0.000000000001, in the full pool and all 2,000 draws, for every list, and for every twin with the permutations of `[8100, pool, 2, t]`, t = 0 to 4. The example of section 4 comes out as printed there | stop |
| e | On 20 shuffles of the same test stream a list against itself has a lead of 0 and no winner, and two makers that change places turn the lead and the interval round. Nothing else of these tries is printed | stop |
| f | A twin has its maker's sizes and overlaps in the same order, for 20 permutations of the test stream `[8100, pool, 2, t]` | stop |

A study that stops for good gets the word `not measured`.

## 11. Two writers

- Both get this plan and the installed library. The second writer does not see the first program or its numbers, and writes failures, lists, shuffles, scorer, rule and counts again. Both may call the library functions that this plan names, and the second writer uses their own scorer.
- **Lists first.** Before any count is compared, the two compare a SHA-256 of every list on every pool (`json.dumps([sorted(group) for group in list])` with whole image numbers from 0 to 1,796, as UTF-8), and one of the failures' image numbers in order. A different hash is searched and repaired before a count is read.
- **With the same streams every count must be the same, try by try,** and leads and interval ends must agree to 0.000000001. Only a try whose interval ends within that distance of 0 may differ. Such tries are counted and printed.
- **A run of their own.** The second writer repeats the counts for the word and for part B with streams `[8181, ...]` in place of `[81, ...]`, so with other shuffles and also other draws of the images. Fisher's exact test below p = 0.001 for a count starts a search. Because the draws differ, a real difference is possible, so the first step is to run the first writer's shuffles with the second one's draws.
- **The word is the first program's,** from the streams of this plan. If the second writer's own streams give another word, it stands in the same sentence. Streams are never pooled.
- **If the two programs differ,** the cause is found from this plan and not from the numbers. The wrong program is repaired under a dated note, and both numbers are printed. If this plan can be read in two ways, the reading is fixed in a dated note, both readings are run, and if they give two words the result is `not shown`, with both printed. A difference that nobody can explain gives `not measured`.

**Tests** (`tests/test_d81_false_winners_on_digits.py`, small made-up lists): the example of section 4, with an image drawn twice and with a type that was not drawn; the shuffle keeps the number of each type; a twin keeps sizes and overlaps; maker 5's strength and the order of equal places on a small example; the word at 120 and 121 and with three and four pairs on one pool; part A at 0.6 and 80%; part B at 49, 50, 150 and 151; later parts refuse to run without the gate.

## 12. What cannot be concluded

- **Not how common false winners are,** and nothing about any published method, table or paper.
- **Not that the rule is wrong for every pair.** The rate belongs to these lists and these pools.
- **Not that one maker is better than another,** also not from the real comparison.
- **Not how often a winner in a real table is false.** The rate says how often the rule names somebody when there is nothing to find. The share of false ones among named winners also depends on how often there is something to find, and nobody counted that.
- **Not that digits are worse or better than driving.** The pools differ in size and in the unit that is drawn (section 2).
- **Not a cause.** Part A is a correlation over ten pairs.
- **Nothing about our driving results.** They are neither stronger nor weaker after D81.
- **Three pools are one data set.** They share images, two of the classifiers are kinds of naive Bayes, and "every pool" is a weaker demand than it sounds.
- The classifiers are simple, and the images are small and clean. Failures of large models may form other groups.
- A maker is not fitted again in a draw. The interval leaves that out, as the paper's does.

## 13. The data's source and licence

What the installed description file (`sklearn/datasets/descr/digits.rst`) states, and nothing more: the set is a copy of the test set of the UCI ML hand-written digits datasets. It has 1,797 images of 8 by 8 whole-number pixels from 0 to 16, in ten classes. The creator is E. Alpaydin, the date July 1998. The bitmaps were made with preprocessing programs from NIST. 43 people wrote the digits, 30 for the training set and 13 others for the test set. **The file states no licence.** We did not look one up, and the paper must not name one on the strength of this plan. No image is copied into the repository.

## 14. Files, order and cost

- **Order:** this plan alone, then repairs by a critic if there are any (alone, with a dated list), the program and its tests, the gate, the counts, the second program, the report.
- **Files:** `results/h21/d81-false-winners-on-digits/run.py`, `results.json`, `second.py`, `second.json`, `report.md`, and the test file. The report opens with the word, the three limits and the numbers that stand beside the word.
- **Parts:** `lists` (failures and lists), `check` (the gate), `tries POOL BLOCK` (four blocks of 500 tries for each pool), `real POOL` (section 7), then `write`. Each part writes one file to a temporary folder outside the repository and prints that it is done, and no count. The counts are first read by `write`, when all parts are there.
- **Settings:** `/opt/miniconda3/bin/python` with numpy 2.4.6, scipy 1.18.0 and scikit-learn 1.9.0, `PYTHONPATH=src`, `OMP_NUM_THREADS=1`, at most four processes at a time. The versions, the machine type and the SHA-256 of the loaded images and digits go into the results file, because random streams and k-means can change with the version.
- **Blocks:** t = 0 to 499, 500 to 999, 1,000 to 1,499 and 1,500 to 1,999. The four processes work on different blocks or pools.
- **Cost:** 0 SU, no paid calls, no download, no GPU. **Measured by the critic** with random groups of made-up sizes, no digit image and only seconds printed: one try with twelve lists, 16 pairs, both scores and all intervals takes 0.011 to 0.016 seconds with the locked scorer on one process. So 6,000 tries are about 1.5 minutes. **Estimated:** ten minutes for both programs with the second writer's own streams, the gates and section 7. If the first block shows that the whole would take more than an hour, the writer stops and adds a dated note. Tries are not cut.

**Changes to this plan** are dated notes below this line. The word, its bar, the eight pairs, the makers, the number of tries and the streams are not changed after the first count is read.

### 2026-12-31, 02:15 PST: the critic's repairs, before any D81 program and any rate

The word, its bar, the eight pairs, the seven makers, the 2,000 tries, the streams and both limits (120 and 121, 80 and 81) are untouched. No maker was run on a digit image. No list, group size, chance level, score, lead or rate on the digits was computed.

**Changed or added, each with its reason:**

1. **"Is the outcome fixed before the run?"** (section 5). The first version said that chance levels can differ, but not that the direction can be foreseen by arithmetic, nor that the rate goes toward 100% with more failures. A reader could have taken a high rate for a surprise. Now it stands openly, the open pairs are named, and pairs that are settled by their form are printed as `nearly always`.
2. **The pairs were picked where we expect the fault** (section 3). Four of the eight are one contrast, separate against nested, and alone can meet the bar. The plan did not say so. If the word rests on them alone, the paper's words get narrower.
3. **The pairs of one form go into the paper** (sections 3, 6 and 9). They are the fairest test that a reader will ask for, and the first version printed them without any place in the paper.
4. **The sentence for `shown` was too kind.** It gave the pairs above 5% and left out those at or below. "The problem is not special to driving" became a sentence about false winners of this kind. The abstract gets one clause at most.
5. **These pools are larger than the driving pools** (sections 2, 9 and 12). 60 to 400 failures were set beside failing drives, but the paper draws pairs, and there are 16 to 40 failing ones. So the rates may not be compared in size.
6. **Two rows for `not shown` could hold together** (section 9), and a writer would have had to choose. Now the order is fixed and the limit on the abstract holds in both.
7. **The nearest known count was missing** (section 1). The plan leaned on D74's 89 to 460, where the lists are shuffled. Our shuffle deals the types, and D74's count for that is 48 to 301.
8. **5% as the line** (section 5) got its reason: types that hang together and fixed groups do not raise it, and a twin with more than 150 winners would mean that a part of each rate is the rule's own fault.
9. **"Its interval is too wide"** (section 8) was a cause that nobody had checked. It now needs the printed width.
10. **Part A is close to arithmetic,** and now says so. A rank correlation without a value counts as below 0.6.
11. **Unit of the draw and of the shuffle** (section 4). Both are single images. What differs, the number of failures in a draw, now stands there.
12. **Gate line b could have stopped the study for no error.** Maker 5's recipe does not promise two groups that share a part. That is now line b2, without a stop. And "stop" now says when a repair is allowed and when the study ends.
13. **The order of the file was checked.** It opens with the digits 0 to 9 three times over, and over the whole file the last figure of the number is the digit in 9.6% of images, about what luck gives. The tie rule stays, and the text now says what is known.
14. **Open spots closed** where two writers could have differed: the three classifier calls, image numbers from 0, t from 0, the four blocks, how equal groups are compared, when repeated groups are dropped, the overlap of two sets without a drawn image, the full pool as no part of the 2,000 draws, the library calls for leaves and nodes, the meaning of mean lead and half width, "inside" the shuffled leads, the form of the hash, and percent with two decimals.
15. **A worked example** (section 4) that both writers can test against.
16. **Cost** is now measured on made-up lists and no longer taken over from D74.

**Tried and found in order:** the four exact intervals and all chances in section 6 and section 8 (worked out again); the choice of the three classifiers from the printed table; the three rows of failures (written again from the text); the score by hand, without a gap; that all 12,126 streams of the plan and its gate differ (numpy treats a missing last number as 0, but no two streams of this plan meet there); that no maker is given the digit, the wrong answer or a score of a single digit; that a maker and its twin have the same chance level; the two methods named in section 3 stand in the paper's list of references; the statements of section 13 against the installed file.

**What the critic could not repair.** (a) One data set stays one data set, and three classifiers on the same images are not three tests. (b) The makers are ours. (c) That the rule for the classifiers was written before the look rests on the planner's record. (d) The bar "four of eight" is a choice. No bar follows from review r73, which speaks of half of the *data sets*. (e) The word may fail on pool 2 only because that pool is small. The table in section 9 then prints all three pools, and no pool is taken out.
