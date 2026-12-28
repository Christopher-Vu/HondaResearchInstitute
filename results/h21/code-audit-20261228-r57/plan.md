# Plan of code audit r57: D64, the descriptions without the words for things

Written on 2026-12-28, 09:56 PST, and committed alone, before any program of this audit exists and before any number of it was made. Post hoc and descriptive. No locked word can change, and no method or cut is chosen by it.
**Known when this was written:** every number in D64's report, its second reader's files and H29's two totals files, code audit r56, and the fields of the public route files. I have opened no description yet. H29's private drives are not opened at all.

D64 was already counted again by a second program that agrees to 1e-16. So this audit does not recount. It imports D64's own loader, cut, grouping and scorer, and stops if the stored margins of the five texts do not come back within 1e-12.
It asks what both programs share: the plan.

**Words.** A **pair** is a route with the unseen object and its **base twin**, the same route without it. The **full** text is a description, the **rest** is that text without the listed words, the **object words** are what was cut. The **matched deal** hands the failing pairs out to the units (failure types) again, and
two pairs trade places only if they have equally many failing drives with the object. A **margin** is a list's score minus its mean score over the deals, its **share** the part of the deals that score at least as high. A share of 0.05 or less is a **yes**.
The **main pool** is H28's seeds 27 to 31 with the first descriptions. All random streams start with 57.

## 1. How often does a list that cannot know the types get a yes?

The texts are handed to other routes, then weighted, grouped and scored as in D64 (K-means seeds 0 to 5, 1,999 deals for each try).

| | Who gets whose texts | What it can show |
|---|---|---|
| **S0** | Failing pairs with equally many failing drives swap the texts of those drives. Base twins keep theirs | Nothing but a coding error. This is the deal itself, so 5% must come out |
| **S1** | Every failing pair, in a unit or not, gets the texts of another one with equally many failing drives with the object, and the texts of that pair's base twins too (drawn with replacement if the numbers differ; from any pair's twins if it has none) | Whether it matters that the deal ignores base twins |
| **S2** | Every failing pair draws one failing pair at random, with replacement and whatever its numbers, and each of its drives draws one text of the same role there, with replacement | Whether copies of a text within a route, and two routes with the same texts, raise the rate. Both are far more frequent here than in the real texts |

- Pools: H28's three, and pools of H29's shape cut from seeds 27 to 31 as in audit r56 (5 types other than Wall, 16 of their failing pairs, at least 5 failing drives in each type, exactly one pair that the deal cannot move). 1,000 tries a pool for S1 and S2 (400 for S0), 2,000 for H29's shape.
- Read for the rest and the full text: the rate of a yes; the rate of a yes with K-means seeds 0 to 5 **and** 6 to 11 (D64 needs both); and the rate for the lead over B3-behaviour, whose groups move with the same routes.
- `about right` is 0.04 to 0.06, as in D63 and r56, with an exact 95% interval.
- **How much do K-means seeds matter when there is no link?** On H29's shape, S1, rest: 20 sets of six seeds for each of 300 lists. H29's recount found a yes for the rest in 10 of 20 sets and a small lead share in 8 of 20 (`h29-second-read.txt`).
  Printed: how often a list without a link gets that many. This reads H29's public totals only.

## 2. Can something trivial make the rest follow the types?

First, what the deal holds fixed, read from the code and checked on 2,000 deals. Then for each trivial thing below:

- **a list from that thing alone:** ten K-means groups for a number, its values as groups for a name, scored and dealt like the others;
- **the rest under a stricter deal:** pairs trade places only if they also agree in that thing (numbers are split at their median over the pairs in the units, names must be equal). The number of pairs that can still change their unit is printed. With under 10 such pairs it is not read.

| Trivial thing | How it is measured |
|---|---|
| text length | words per description, full and rest (mean of a pair's failing drives) |
| failing drives per route | with the object (held fixed by the deal, so the list from it alone must give the same score in every deal) and of the base twin |
| seeds | the seed of the drive; for a pair, the mean of its failing seeds |
| the road | town, weather, base scenario and place on the map, from the route files |

- **One text per route.** 300 draws of one failing drive for each route (pair and role). Every pair in a unit then has one drive, so all of them can trade places. This takes out at once: the number of failures, the seeds, and near-identical descriptions of one route. Printed: mean margin, and how many of the 300 shares are a yes.
- **Near-identical descriptions:** how many couples of rests have a cosine of 0.8 or more: in one route, between a route and its twin, between two pairs of one type, and of two types. Counts only.
- **The road, four direct calculations.** (a) The lists from road facts alone, above: how large a margin does the road give? (b) The rest likeness of D64, counting only couples of pairs that share neither scenario, nor weather, nor a place within 300 m, against the same count in the deals.
  (c) The rest's groups with at most one pair of each scenario in a unit, 300 draws. (d) For the pairs in units whose two routes both fail: each drive with the object gets the rest of one of its own base-twin drives (300 draws), and the groups are made again. The describer never saw the object
  in those. Beside it the same pairs with their own rests.
- **Reading:** a thing is *enough* if its list alone has a margin of at least the rest's (0.035). It is *not needed* if the rest keeps a yes under the stricter deal, or with that thing taken out. The strongest of them is named in the report.

## 3. Is the word list fair?

I read random words in their places, without the type, the route or any score beside them, and before any score of part 3 exists.

- **What is left:** 400 random content words (no function words) of the rests of drives with the object, and 200 of base twins. Classes: *names a thing* (any object, person, animal or vehicle that is no part of the road), *hints at one* (it makes sense only if there is a thing, as "blocking" or a colour), *road or scene*, *what the car did*, *other*.
- **What is taken:** 300 random words that the strict cut takes from drives with the object: *names a thing*, *describes it*, *road, traffic or driving word that is lost*, *other*.
- **The whole left-over vocabulary** on the main pool, each stem by itself: names a thing, may name or hint at one, neither.
- **Then the second cut:** the strict list plus every stem that I called a name or a hint, with the same rule. Its rest is grouped and scored with both descriptions and both sets of K-means seeds, beside 200 random cuts of equal weight from words that neither list has. If the link goes away, D64's `both` rests on names that slipped through.
- One reader, a language model, and no second opinion. The samples and the word classes are private. Their SHA-256 is printed. Only counts are published.

## 4. Does the cost of the cut hang on how the random cuts are drawn?

Main pool, 1,000 cuts of each kind, K-means seeds 0 to 5 and 6 to 11; the second descriptions with 300 cuts. Printed: mean margin, how many cuts are at or below the rest's margin, and the cut share.

| | The random cut |
|---|---|
| **as stored** | whole stems, unlisted content words, until as much weight is gone |
| **by words** | the same, until as many words are gone |
| **any word** | by weight, function words may go too |
| **as frequent** | by weight, but each stem is one of the ten unlisted content stems whose number of texts is nearest to that of a listed stem |
| **as route-bound** | by weight, nearest in number of texts and in how often a word that stands in one drive's text also stands in the same route's other texts. This number knows no types |
| **by the cut's own rule** | by weight, whole stems with up to two words before each place where they stand, as the strict cut does |

- **Many seeds:** the rest and 300 cuts of the first and the fifth kind, with the mean margin over ten sets of six K-means seeds in place of one set.
- **The other claim, "the object's words are enough":** 1,000 texts that keep only random unlisted content stems of the same weight as the object words (kinds "as stored" and "as route-bound"). If such texts do as well (margin 0.049 or more in over 5% of draws), being enough is no property of the object's words.
- **Reading:** the claim "losing those words costs more than losing as much other text" is firm if every kind has a cut share of 0.05 or less with both seed sets.

## 5. Do the texts say what the evidence carries?

Every D64 sentence in the mock paper (Section 4.1, Appendix E, Appendix G), `research/findings.md`, `docs/STATUS.md`, the reports of H28 and H29 and D64's own report, beside parts 1 to 4. The audit proposes text and applies none.

## Guesses

S0, S1 and S2 `about right` on H28's pools (90%, 75%, 75%) and on H29's shape (90%, 65%, 70%). Text length is enough: 5%. The road (scenario) is enough: 85%. One text per route: a yes in over half of the draws: 75%. Likeness without shared roads still a yes: 50%. Twin texts give a margin of at least half of the pairs' own: 50%.
Names or hints among the left-over content words with the object: 15% of them. The second cut still a yes on the main pool with both descriptions: 65%. Cut share 0.05 or less for every kind: 60% (the likeliest to fail is "as route-bound"). Random texts of 14 words do as well as the object's words in over 5% of draws: 15%.

## Limits known now

This is one more look at H28's drives after their results. The three test pools are not here. The shuffled texts are SimLingo's, so part 1 says nothing about how TF++'s descriptions behave, only about the pool's shape. No number by failure type is made.

## Added after results were seen (10:35 PST)

These follow-ups were written after the numbers they follow. They explain, and none of them takes back a part of the plan.

- **Part 2.** The first output showed that the scenario of the base twin alone gives a list with the rest's margin, and that the rest loses its yes in one of two reads when the deal also holds that scenario fixed. Added: the same deal for the other lists (so that few movable pairs can be told from no link), and the deal that holds the
  scenario and not the number of failures. For the draws with no two pairs of a unit on one road, the pairs left out at random are now taken unit by unit, which is the fair comparison. For the twin texts: the same pairs' own full texts and object words.
  The likeness of the base twins went away without couples that share a scenario, so the drives with the object are now read on the same pairs too.
- **Part 4.** The unlisted words cannot match the listed ones in how they are bound to a route (0.46 was reached, 0.60 is needed), and this number also grows with how common a word is. Added: the same number minus the share of all drives that hold the word (**tie to the route beyond chance**), what the
  unlisted words can reach at most, and a straight line of margin on it over the cuts, read at the listed words' value. That is an extrapolation and is called so.
- **Part 1.** S0 on the main pool read 0.077 in its first 400 tries. It must give 0.05 by design, so 1,600 more tries were added, to tell a coding error from chance.
- **Part 4, second.** Over ten other sets of K-means seeds the rest's mean margin was 0.026, where seeds 0 to 5 give 0.035. So the main pool is read with the 20 sets of seeds that H29's recount used (margins and shares; which word needs the cut share, which is not made for each set).
- **Part 2, second.** The list from the twin's scenario had the rest's margin, so by this plan's rule the road is *enough*. But 12 of the 40 pairs in units have a twin that names no scenario, and that list puts them all in one group. Added (`trivial.py unnamed`): the same list with those twins apart or in no group,
  the stricter deal with those pairs held in place, and the likeness without couples of two such twins.
