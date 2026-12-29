# D73: does the captions' lead on the three test pools stay when both lists are built by one rule? (one command for Chris)

**Post hoc for the test pools.** Written 2026-12-29 at 03:46 PST and committed alone, before any D73 program. The scores and leads of the three pools are known, and D72 has read the same question on H28's drives. So nothing here is a test, and **no pre-registered word changes**: Finding 1's stay, and so do H27's, H28's and H29's.
None of the numbers that this plan asks for has been read on a test pool. The plan covers a part of concern 505 of `results/h21/review-20261228-r72.md` ("signal, picture window, grouping method and list shape change together").
**Changed by a second reader on the same day, 04:11 PST, before any D73 program.** The last section lists the changes, why each was made, and which way it moves the words.

## Words

- A **pair** is one Fail2Drive route with an unseen object and the same route without it. A **type** is a failure type that counts on a pool (its primary units). **D66** is the package of five checks of Finding 1 on the same pools (`docs/research/experiments/d66-test-pool-checks/protocol.md`), and D73 copies its form.
- A **row** is one method's ranked **list** of **groups** of failing drives. Only the first ten different groups count. The **caption row** has six **runs**: a language model sorted the same descriptions six times. **Behaviour** is B3-behaviour, which groups speeds and rule breaks.
  The number of caption groups is public: 59 names on SimLingo, 60 on TF++ and 59 on UniAD, so five runs of ten groups and one of nine, or six runs of ten.
- A list is **separate** if no drive is in two groups. The captions' lists are separate, at most ten groups, largest first. A list is **nested** if it comes from one tree of groups that is cut into 2, 3, 5, 6 and more parts. Behaviour's list is nested.
- The **score** is the locked one: for one type and each k from 1 to 10, take the best overlap of the type's failing drives with any of the first k groups. Average the ten values, then average over types.
- A **lead** is the captions' score minus behaviour's. Its **interval** comes from 2,000 draws of the pairs with the lists kept as they are (the locked one, seed 0). It **lies above 0** if its lower end, not rounded, is above 0 (above 0.000000000001 in the program, so that rounding noise does not count). It speaks about other roads with these same lists. It leaves out what new descriptions, new sorting runs or a new tree would change, so it is too narrow for "would this happen again".
- **Way 1:** behaviour gets the captions' kind of list, and the captions stay as they are. **Way 2:** the captions get behaviour's kind of list, and behaviour stays as it is.
- **L0** is the printed lead, **L1** the lead that is left in one way, and **C** = L0 - L1 is what the new list moves. TF++ has a second L0 (section "The lists").
- To **deal** is to hand the failing pairs out to the types again at random. In the **matched** deal only pairs with equally many failing drives trade places, and all drives of a pair stay together.

## Question

Finding 1 says that captions rank above behaviour on three test pools. The two rows build their lists by different rules. Does each lead still lie above 0 when both rows have one kind of list, whichever of the two is changed?

**Was this answered before? No.** D72 asked it on H28's SimLingo drives (`results/h21/d72-one-grouping-rule/report.md`). On seeds 30 and 31, the only part with a lead to read, the lead of +0.056 became +0.031 [-0.025, 0.081] in way 1 and -0.008 [-0.044, 0.030] in way 2, and with the second descriptions +0.046 became +0.023 [-0.039, 0.075] and +0.006 [-0.033, 0.045].
D71 showed on a made-up pool that one perfect signal scores 0.40 by the captions' rules and 0.22 by behaviour's. The paper says that nobody has measured how much of a real lead comes from this.

**Both ways count the same here.** D72 planned words for way 1 only, and its second reader added them for way 2 after the numbers were known. D72 did not settle which way is fairer. A separate list cannot hold a group and its parts at once. A nested list spends places on unions of groups. So D73 gives one joint word that needs both ways, and no text may name only the way that suits it.

## What the stored files allow (read in committed scripts only, nothing opened)

`TFPP` is Chris's `hri-tfpp` clone, `DEV` his `hri-dev` clone, and `$U` is `results/savio/f2d-views/uniad-test-final-20261122-1744`. Manifest, outcomes, routes to keep, caption groups and behaviour's list are D66's files. D73 needs three more for each pool:

| | SimLingo | TF++ | UniAD, final read |
|---|---|---|---|
| Speeds and rule breaks of every drive (way 1) | `TFPP/results/savio/f2d-dev/simlingo/sprint/a3/cache-fullspeed.npz`, or else `TFPP/results/savio/f2d-dev/round2/simlingo/cache-w50.npz` | `TFPP/results/savio/f2d-heldout/tfpp/cache-w50.npz` | `DEV/$U/cache-w50.npz` |
| Named by | `f2d-dev-simlingo/heldout.sh:14`, `round2.sh:12` | `heldout.sh:27` | `f2d-unpooled/uniad_read.sh:80` |
| Descriptions, with each run's groups (way 2) | `TFPP/results/savio/f2d-views/caption-c/groups.json` | `TFPP/results/savio/f2d-views/caption-d/groups.json` | `DEV/$U/caption/groups.json` |
| Which drive a description belongs to | `TFPP/results/savio/f2d-views/caption-mapping-simlingo.json` | `TFPP/results/savio/f2d-views/caption-mapping-tfpp.json` | `DEV/$U/caption-mapping.json` |
| Named by | `f2d-views-caption/score_simlingo.sh` | `score_tfpp.sh` | `f2d-unpooled/uniad_caption.sh` |

- **Way 1 is possible on all three pools.** `b3_behaviour.py` made each stored list from exactly the first file. The program reads its route ids, speeds, steps and `meta` field, and none of its activations.
- **From behaviour's stored list alone only a part of way 1 is possible.** The first ten groups always hold the whole cut into six parts, because the cuts into 2, 3 and 5 give at most eight groups and the cut into 6 adds two (checked on 400 made-up trees too). The cut into ten parts is not there. What is lost: the captions' number of groups, and with it four small groups at the end of the list. On H28's drives six groups gave nearly the same share as the main rule (41% and 51% beside 44% and 49%).
- **Way 2 is possible on all three pools,** because `groups.json` holds the descriptions beside the runs. The program opens them. It prints nothing of them.
- **Way 2 without descriptions is possible in a weaker form:** the caption groups joined at random. That needs D66's files only.
- **Fields, checked against the scripts that write them.** The feature files hold `route_id`, `ego_speed`, `step` and `meta` (`success`, `failure_step`, `infractions`), by `cache_pool.py`. `groups.json` holds one pool, named `c` (SimLingo), `d` (TF++) or `e` (UniAD), with `captions` (`id`, `scene`, `reason`, `mode`) and `runs` (`modes` with `name` and `members`), by `agents.py` and `api.py`. A mapping gives the `route` of each id under `mapping`. The program asks for the pool by its name.
- **Every scored failing drive should have a description:** 357 of 357, 230 of 230 and 837 of 837 (`f2d-views-caption/protocol.md` and the comparison table).
- **Assumptions, not checked:** D66's own, and that these files still exist and are the ones that were used.

## The lists

**Way 1.** For a caption run with K groups, behaviour's failing drives go into one Ward tree (D72's `cut_once`, with the features and scaling of `b3_behaviour.py`), and the tree is cut once into K groups, largest first. Every scored failing drive is in exactly one group. The rebuilt row has six lists, one for each caption run, and its score is the median over them in every draw. Where K is equal the lists are equal, so on TF++ all six are one list. K counts the groups of a run that hold a scored failing drive.

**Way 2.** Each caption run's own groups are joined step by step by their words (D72's `nested_captions` with D64's word weights over the full descriptions), and the recipe's cuts of that tree give a nested list. Whole groups are joined and none is split. Drives that a run left out stay out. Behaviour's list is the stored one.
**Way 2 is the harder one for any true lead.** The ten places are full after the cut into six or seven parts, so with nine or ten caption groups some never stand alone. The highest score that a nested list can reach is also lower: 0.45 in place of 0.60 at SimLingo's sizes (D71). So an L1 that is not above 0 in way 2 can come from this limit alone.

**On TF++ behaviour's tree saw other failures than the captions.** The captions sorted the 230 failing drives whose failure repeated. Behaviour's stored tree holds all failures of the first drive, about 355 by my arithmetic (1,196 outcomes less the 841 passing drives that are kept). So there each way has two versions, and each version has its own L0, so that C holds the change of the list rule and nothing else:

| | a. Same failures | b. As stored |
|---|---|---|
| Behaviour's own kind of list | Made again by the recipe from the 230 scored failing drives (the scaling still uses all drives) | The stored list |
| L0 | The captions as they are minus that list | The printed lead |
| Way 1 | The tree of the 230 is cut once into K | The stored tree is cut once into K. Then the drives that are not scored leave, empty groups go, and the rest is sorted by size again |
| Way 2 | Nested captions minus that list | Nested captions minus the stored list |

A way lies above 0 on TF++ only if both of its versions do. **The program decides by the files and not by the pool's name:** where the failing drives in the feature file are the scored ones, there is one version, as I expect on SimLingo and UniAD. Where they are not, there are two.
Version a gives both rows the same failures, but not the same drives: the captions saw pictures of a second drive, and the speeds come from the first. **L0 of version a is printed on its own**, because it asks something else than the list rule. Step 9 of review r72 asked Chris for a number of this kind.

**Beside the main lists, on SimLingo and TF++.** They give no word. UniAD gets none of them, because no word there could change, and each more total about its two types tells a little more about them. If the interval of one lies above 0 and its way's does not, or the reverse, the report says so in the same sentence. On TF++ each has both versions, except the six groups, which have version b.
- Way 1 without groups of one drive (D72's A3). No caption run on H28's pools holds such a group, and behaviour's trees do.
- Way 1 with equally large groups in the opposite order on both sides (D72's A4).
- Way 1 with the six groups that the stored list holds. **This one leans towards the captions:** on made-up pools its L1 lies above 0 far more often than the main rule's (section "Tried by the second reader").
- Way 2 with the caption groups joined at random, 300 times: the middle and the highest L1 at the point (the functions of D72's second reader). It has no interval, so it is only given beside way 2's point.
- L0 and L1 of both ways on the order-free score, which is the best overlap with any of the ten groups. On H28's drives it did not say the same as the locked score. These are sizes, and they never reach the abstract.

**The chance ruler.** Beside every score stands its mean over 10,000 matched deals (D63's, with D66's random stream `[63, 5, 1]`, the same deals for every list). It shows what a list reaches by keeping a pair together without knowing any type. If D66 finds that the matched deal cannot be read on a pool, that pool gets none. The ruler gives no word.
**The dealt word of L1.** D66 asks whether deals reach the printed lead. That does not cover what is left of it: part of L0 can follow the types and L1 can still come from the pairs alone. So for each way the program also asks whether 5% of the same deals or less give an L1 at least as large, and prints only `above dealt units` or `not above dealt units`. Where D66 finds that the matched deal cannot be read, the line says so, and that is no support. UniAD gets no such line.

## Checks before a number is printed

1. **D66's gate.** Routes, failing routes, types, both scores and the lead with its interval must equal `docs/research/comparison-table.md` to its three decimals. If one differs, nothing else about that pool is printed.
2. **The features give behaviour's stored list again,** all ten groups in order. If no file does, way 1 is read with the six groups. They cost behaviour places, so such an L1 above 0 counts as `not read`, and one that is not above 0 counts. The word then says "read with six groups". Tried on made-up pools: where the six-group L1 was not above 0, the main rule's was above 0 in at most 24 of 167 pools at SimLingo's size and 7 of 44 at TF++'s, in the lines of the table below with 40 such pools or more. So a bad word can come from a missing file, but rarely.
3. **The descriptions belong to the runs:** the groups in `groups.json`, turned into routes by the rule of `to_axes.py`, are the scored caption groups, and the described drives are the scored failing drives. Ids are compared as text. If not, way 2 is `not read` and only the random joins are printed (on UniAD nothing).
4. **Every new list is right:** separate, with every scored failing drive once and falling sizes, and K groups in version a. A nested caption list joins whole groups only. A version that fails this is `not read`, and so is its way, unless its other version was read and is not above 0. The program does not repair a list.
5. **Nothing moves by itself:** the captions' own list in behaviour's place gives a difference of exactly 0.

## The words and their limits, fixed now

| Joint word for one pool | Rule |
|---|---|
| **`cannot tell`** | The pool has fewer than 4 types, or a way is `not read` |
| **`above 0 both ways`** | L1's interval lies above 0 in way 1 and in way 2 |
| **`above 0 one way only`** | It does in one of the two. The word always names the way |
| **`above 0 neither way`** | It does in none |

- **UniAD gets `cannot tell`, and this is known now.** It has 2 types and at most 10 failing pairs. At that size lists with no link to the types earn a false winner in 13% to 90% of made-up tries (D67), and the matched deal mostly cannot be read (D69). The study's locked limit is 2 types, so this one is stricter. It holds back a good word and a bad one alike, and **UniAD's numbers are printed and go into the paper all the same.**
- **A size word for each way, from D72's rule and its function:** `most of the lead goes` if C is at least half of L0, C's interval lies above 0 and L1's does not. The other words of that rule, and its clauses for "more than half is not shown for other pairs", stay as they are. On TF++ a way gets a size word only if both versions give the same one, else `cannot tell`. The paper may say that a lead hangs on the list rule only where both ways say `goes`. Where one way says it, the text names the way.
- **What the joint words do not say.** `above 0 both ways` does not say that the lead is as large as before, that captions are the better signal, or that they know a type at all. `neither way` does not show that no lead is there.
- **Support needs three dealt words too.** `above 0 both ways` counts as support for Finding 1 only on a pool where D66's first check says `above dealt units` for the printed lead, and where the L1 of each way gets that word as well (on TF++ in both versions). Made-up lists that keep the drives of a pair together, and know no type, earn `above 0 both ways` in 95% of tries at SimLingo's size and 42% at TF++'s.
- **Every joint word and every size word stands beside its two rates** from the made-up pools below: how often lists with equal signals earn it, and how often captions that truly lead by about the printed size earn it. This holds for good and bad words alike, in the report, in Section 4.1 and in the appendix.
- **Close to the line.** If the lower end of an L1 that decides a word lies within 0.003 of 0, ten other random streams (seeds 1 to 10) run too. That way (on TF++ that version of it) then lies above 0 if at least 6 of the 11 streams say so. The size word uses the same answer. The printed interval stays seed 0's, and the count stands beside the word. UniAD needs none of this, because it gets no word.

**How likely is each word? Known before the run.** If the intervals keep their width, a lead stays above 0 only if C is smaller than L0's lower end: about 0.006 on SimLingo, 0.033 on TF++ and 0.010 on UniAD. On H28's pools behaviour's list gained about 0.025 in way 1, and the captions' list lost 0.037 to 0.065 in way 2. So the good word is nearly out of reach on SimLingo, and on TF++ way 2 is the hard one.
The made-up pools say how much such a word can tell. On SimLingo, where the printed lead is small, captions that truly lead by about as much still get `neither way` in 28% to 63% of tries. On TF++, where it is large, they get it in 1% to 4%. **So `neither way` says little on SimLingo and more on TF++.**
**This plan is more likely to take support from Finding 1 than to give any.** It is still worth one command, because the paper says in two places (its appendix and its Limitations) that the size is not measured.

## What each word changes in the paper

The paper is `docs/mock-paper/neurips/main.tex`. "Pools with a word" are SimLingo and TF++.

| Sentence today | `above 0 both ways` | `one way only` or `neither way` |
|---|---|---|
| Abstract: "only the descriptions rank above behaviour on all three" | No change, and no word of support is added | A sentence follows it: "Post hoc, with both lists built by one rule the lead is not above 0 on ...", with "in one of two ways" or "in either way" |
| Introduction, Finding 1: "ranks above behaviour on all three test pools", and after it "We do not count this as a win: ..." | No change | One more reason in the second sentence, with the pool's name. The first one stays, because it speaks of the plan's rule |
| Figure 1's caption: "Only the caption row (top) lies above 0 in all four panels" | No change | "with each row's list built by its own rule" is added |
| Section 4.1, first paragraph, the three leads | With support (three dealt words): "On ... it falls to ... or ..., depending on whose list is built again, and stays above 0 (post hoc)". Both numbers are given. Without support this stands in the appendix only, with the dealt word that failed | Both numbers of that pool follow its lead, and the text names the way (on TF++ the version too) that fails, with the two rates of that word |
| Section 4.1: "So of these five pools only SimLingo's test pool shows a lead over a rival that beats its floor. Even there a part of it can come from the list rules" | If the pool is SimLingo, with support: "but it stays above 0 when both rows have one kind of list". Without support: no change | If the pool is SimLingo: "and it is not above 0 when both rows have one kind of list (in one of two ways, or in either). So on none of the five pools does such a lead stand both ways". D66's word on TF++'s rival is applied first |
| Section 4.1: "captions score higher than behaviour on Fail2Drive's visible types" | No change | "captions with their list rule score higher than behaviour with its own" |
| Section 4.1 on TF++, whose captions "saw only failures that repeat" (Section 3) | L0 of version a follows TF++'s lead, whatever it is: "... when behaviour's list is made from the same failures" | The same |
| Appendix, "How much of any real lead comes from this is not measured", and Limitations, "how much of it comes from the rules is not measured" | Both become the measured C of each way for the three pools, beside D72's. On TF++ this is C of version a, with version b beside it | The same, with any word |
| Discussion, Limits: "63 reported" post hoc checks | The 63 stays, because the paper's timeline says that it counts checks of the dev pool and of fresh seeds. The same sentence then names D73 as one more look at the test pools, beside D66 | The same |

- **UniAD, with `cannot tell`.** Both numbers stand in the appendix. If one of them does not lie above 0, they also stand beside +0.048 in Section 4.1, the Discussion's "On the blind model captions rank above behaviour" says so, and the abstract's "on UniAD by +0.048" gets "with each list built by its own rule".
- **If L0 of version a on TF++ does not lie above 0,** that is a reason of its own, whatever the joint word is. Then the abstract and Finding 1's bullet in the introduction say "on TF++ not when behaviour's list is made from the same failures (post hoc)".
- **SimLingo or TF++ with `cannot tell`,** because a way was not read or because of the made-up pools below: if a way that was read does not lie above 0, the sentences change as for `one way only`. If none fails, nothing changes but the appendix, which gives the numbers and the reason.
- **If a lead fails in one way, the paper says which way fails, and gives the other number in the same sentence.** It does not say that one way is the fairer one.
- **The abstract has no room for the two rates.** It says "is not above 0" and never "is gone" or "comes from the list rule". This leans against the captions, and the rates stand in Section 4.1.
- The heading "captions pass the rule against behaviour, but no win is shown" stays in every case, and so does the advice to start from the infraction log. No word here lets the paper say that captions carry the better signal, because a language model still sorts them and a tree sorts behaviour.

## How the looks are counted

- For each pool D73 is **one** post hoc look with two ways, after its outcomes, its scores and its lead were read and after D72 was read. D66 is another look. The ledger of looks covers H28's drives only, so the report names every earlier committed read of these three leads.
- **No correction is made.** The good word needs two intervals to pass (four on TF++), so more looks make it harder and not easier. The bad words get easier: a true lead can miss one of them by bad luck. The made-up pools below say how often, and that rate stands beside the word.
- D66's checks 3 to 5 and D73's two ways cut the same three leads. They are not separate results. The three pools share their 100 pairs, so they are not three independent results either.
- These leads were printed because they lie above 0, and a lead that is picked in that way is likely too large. That leans towards the good word in both ways, because way 1 keeps the captions' list and way 2 keeps behaviour's.
- Every pool, both ways and every number beside them go into the report, whatever they say. If the program runs again after a repair, the report gives both outputs.

## What is printed, and what is not

**Printed for each pool:** the line of the table; the smallest and largest number of groups in a caption run; every score with its chance level; every L0, L1 and C with intervals; the size words; the dealt words of L1 (not for UniAD); the numbers beside the main lists (not for UniAD); the joint word, with the count of streams if it is close; and the number of a check that failed. Every size has three decimals. **Not printed:** a route, a description or a word of one, a group's name or size, a type, a number for one type, how many drives a run left out. The program writes no file. A crash prints the kind of error and nothing of its message.

**What could a reader work out on UniAD?** It has two types, so a total is the mean of two numbers. One total does not give the two parts. The table already prints such totals for eight rows, and scores by type for four of them, so a new total tells about as much as those do. Two numbers of D72 could tell more, and they are left out on every pool:
- The share of draws in which a group of one drive matches a type by luck. It depends on how many pairs each type fails on.
- Any count of deals at or above a lead. D66 handles that share with its own rule. D73 prints no such count or share for any pool, only the two dealt words, and none for UniAD. A mean over deals needs the private lists to be turned back into anything, so it may stand.

**No new look at H28's or H29's pools.** H29's drives stay closed. The program runs on H28's pools only inside its test, which compares with D72's stored numbers and prints none.

## Tried on made-up pools before Chris is asked

The program's own functions run on made-up pools that D67's `made_up_pool` draws from the test manifest. Everything below is fixed now, so that nobody can choose it after the counts.

- **Sizes:** SimLingo's (7 types, 32 failing pairs behind them, 357 failing drives) and UniAD's (2, 10, 837). For TF++ a pool of 6 types, 28 pairs and 355 failing drives is drawn first. Then pairs of one traffic seed leave at random until 230 failing drives are left, so that both versions of each way run as on the real pool. The 28 is a guess, because the number is not public. A pool with a type that has no failing drive left is drawn again.
- **Signals:** each row gives every failing drive a name: its type with chance p, else its pair with chance q, else a name that no other drive has. Each row draws its own names. Each name gets a random point in a space of nine numbers (normal, with spread 1), and each drive lies near the point of its name (normal noise with spread 0.5).
- **Behaviour** grows the recipe's tree on its points, and `b3_behaviour.py`'s rule cuts it.
- **Captions** draw the noise six times, and cut each tree once: five runs into ten groups and one into nine, and for TF++ all six into ten. In way 2 a run's groups are joined by the middle points of the groups in place of the word weights. Random joins are counted beside it.
- **No made-up descriptions.** The first version had some, with words of the name in them. In my tries such words were a second and cleaner signal for the captions: with equal signals (p = 0.6) L1 of way 2 lay above 0 in 51% of pools with them and in 12% without.
- **Each line** draws pools until 200 have an L0 above 0, but at most 2,000. The random stream is `[73, size, line, pool]`. The dealt words use 999 deals.

| World | p of captions and behaviour | q of captions and behaviour | What it shows |
|---|---|---|---|
| A. Only the list rule differs | 0 and 0; 0.3 and 0.3; 0.6 and 0.6; the last one again with noise of 0.3 and of 0.9 | 0.6 and 0.6 | How often lists with equal signals earn each word |
| B. Captions really know more | 0.3 and 0. Then two lines whose mean L0 lies on both sides of the printed lead: 0.4 and 0, 0.5 and 0 (SimLingo); 0.7 and 0, 0.8 and 0 (TF++ and UniAD) | 0.6 and 0.6 | How often a true lead earns each word |
| C. Captions keep pairs together better, and no row knows a type | 0 and 0 | 0.9 and 0.3 | How often a lead without any type earns `above 0 both ways`, and how often support |
| D. The same, and both know the types equally well | 0.3 and 0.3 | 0.9 and 0.3 | The same for a part of the lead |

Counted for all pools, and again for the pools whose L0 lies above 0, because the real ones were picked like that. The mean L1 of each way stands beside the counts. The rates that go beside a word are those of the picked pools: the highest of the five lines of world A, and both of the two last lines of world B.

- **World A:** if `both ways` comes out in more than 20% of the picked pools of SimLingo's or TF++'s size in any line, a pool of that size gets `cannot tell` in place of this word.
- **Worlds C and D:** if `both ways` with the three dealt words comes out in more than 20% of the picked pools in a line, no pool of that size counts as support.
- **World B:** no bad word is held back, however high its rate is. This leans against the captions, and the rate says how much.
- UniAD's size is counted too. No rate there gives UniAD a word.
- Nothing else in this plan changes after these counts. If they show a fault in the program, it is repaired, they run again, and the report says so.

### Tried by the second reader

I ran about 13,000 such pools in scratch programs that are not committed. They followed the rules above, with caption runs of 8 to 10 groups, 499 deals, the dealt words on TF++ in version b only, one random stream for the draws, and 300 to 700 pools a line. My scorer gave D72's scores to within 0.0000000000000001, and my nested lists were D72's in 118 of 120 cases (in the other two, equally large groups stood in another order). **So the two limits of 20% are not blind:** I expect neither of them to be passed. The program's own counts replace the ones below.

| World, p (q as above) | SimLingo's size: L0 above 0 | Of these: both ways, one way only, neither way | TF++'s size: L0 above 0 | Of these: both ways, one way only, neither way |
|---|---:|---:|---:|---:|
| A, 0 and 0 | 192 of 700 | 0%, 1%, 99% | 138 of 500 | 0%, 0%, 100% |
| A, 0.3 and 0.3 | 289 of 700 | 2%, 9%, 88% | 167 of 499 | 0%, 6%, 94% |
| A, 0.6 and 0.6 | 328 of 700 | 4%, 22%, 73% | 190 of 500 | 2%, 11%, 87% |
| A, 0.6 and 0.6, noise 0.3 | 184 of 400 | 5%, 24%, 71% | not tried | |
| A, 0.6 and 0.6, noise 0.9 | 147 of 400 | 10%, 15%, 76% | not tried | |
| B, 0.3 and 0 | 376 of 700 | 1%, 9%, 90% | 235 of 500 | 0%, 2%, 98% |
| B, 0.4 and 0 (SimLingo); 0.7 and 0 (TF++) | 417 of 500 | 15%, 22%, 63% | 300 of 300 | 83%, 14%, 4% |
| B, 0.5 and 0 (SimLingo); 0.8 and 0 (TF++) | 487 of 500 | 49%, 23%, 28% | 400 of 400 | 95%, 4%, 1% |
| C, 0 and 0 | 500 of 500 | 95%, 5%, 0% | 496 of 500 | 42%, 32%, 26% |
| D, 0.3 and 0.3 | 616 of 700 | 26%, 28%, 47% | 380 of 499 | 5%, 12%, 83% |

- **With equal signals the list rules alone put L0 above 0 in 27% to 47% of pools** at these two sizes. Over all pools the mean L1 then lay within 0.003 of 0 in both ways, as it should. Over the picked pools it was +0.004 to +0.019, although no row knew more than the other. D66's first check does not help here: with p = 0.6 it said `above dealt units` for 309 of the 328 picked pools, because both rows do follow the types.
- **`above 0 both ways` needs the dealt words.** Pairs alone earned it in world C. With D66's word for L0 beside it 5% and 3% were left at the two sizes, and with the words of both L1 as well 1% and 1%. In world D the three numbers were 26%, 15% and 4% at SimLingo's size. In world B the two extra words took away no pool.
- **The size word `goes` comes easily in way 2.** On SimLingo's size with a true lead of about the printed size, way 2 said `goes` in 22% to 40% of the picked pools and way 1 in 3% to 11%. With equal signals (p = 0.6) they said it in 72% and 79%.
- **The interval is about fair for way 1 with equal signals, and too generous for way 2 with strong ones.** Over all pools L1 lay above 0 in 0% to 5% in way 1, and in 0% to 14% in way 2, where a fair interval gives about 2.5%. Why was not checked.
- **At UniAD's size** `both ways` came out in 0% of picked pools with equal signals, in 44% and 61% with a true lead of about the printed size, and in 31% with pairs alone.
- With six groups in place of K, L1 of way 1 lay above 0 in 99 of the 328 picked pools with equal signals (p = 0.6), and with K in 26.

## Checks on the program

1. On H28's three pools and both sets of descriptions it must give D72's stored numbers again to within 0.000000001, on both scores: L0, L1 and C of way 1 with its alternatives, L1 and C of way 2, and the chance levels with pairs kept.
2. On made-up files with marked route names, group names, types and description words: no mark in the output. A missing file, a file of another shape, features that do not give the stored list, descriptions of other runs and a wrong lead each give a message that names the file, the check or the pool only.
3. On a made-up pool with a keep list the two versions of each way differ, and without one there is one version. The first ten different groups are taken before the cut to the kept drives, as in the comparison table, also in the lists of version b that are stored.
4. D66's part of the output is D66's own output, character for character.

A second reader checks this plan and the program before Chris is asked.

## Files, command and cost

`results/h21/d73-list-rule-test-pools/run.py`, `trial.py` with its counts, and `tests/test_d73_list_rule_test_pools.py`. It reuses D66's list of files, its reader and its gate, D72's lists and word rule, the random joins of D72's second program, D64's word weights and D63's deals, all imported. These programs load in a copy of the repository that holds none of the private data (checked today, and again by the second reader, who also compiled them with Python 3.10).

**One command runs D66 and D73.** D73's program first calls D66's `main`, unchanged, so D66's text comes first and is the same as from D66's own command. Then it prints D73's part. D66's plan and program are not touched. If Chris has already run D66, he gets the same D66 text again, and that is a check. If D73's part fails, D66's text is already on the screen.
**One difference must be told to Chris:** D66 never opens descriptions, and D73's part does. If he does not want that, D66's own command still stands.

From the root of any clone of this repository that has this file, with Python 3.10 or later, numpy, scipy, scikit-learn and PyYAML, and no graphics card:

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src
S=/global/scratch/users/christophervu
python results/h21/d73-list-rule-test-pools/run.py $S/hri-tfpp $S/hri-dev
```

It also runs as D66's job with this program's name in place of D66's, with the same limit of 30 minutes. The output (totals only) becomes public only if Chris agrees.

**Time, an estimate:** D66's part takes about 20 seconds for the three pools on a laptop. For D73 I timed made-up pools of the three sizes: 18 lists take 0.05 seconds for 2,000 draws and 0.2 to 0.3 seconds for 10,000 deals. So D73 should add less than a minute. Neither has run on Savio. The made-up pools cost laptop time only (a guess: 30 minutes, in steps of about two). There is no model call and no download.

## Left out

- **The other rows** (the infraction log, the activation rows). Finding 1 compares captions with behaviour. Step 9 of review r72 also asks for the interval of captions minus the log on UniAD. This reader could give it, but it is another question and needs its own line in a plan.
- **The second kind of chance** of D72 (drives shuffled one by one), because it breaks pairs up.
- **The pooled lead,** as in D66: the pairs are shared between models.
- **More ways to join or to cut.** On H28's drives five ways to join the captions gave one word on the locked score, and other numbers of groups moved the word of one set of descriptions. The six groups and the random joins stand for them here.
- **A retuned tree or a new sorting by a language model.** The first would be fitted to pools whose answers are known, and the second needs a paid model.

## Guesses (mine, none is a result)

1. All files are there and all checks pass on the three pools: 65%.
2. Behaviour scores higher in way 1 on SimLingo and TF++, by 0.01 to 0.03.
3. The captions lose more in way 2 than behaviour gains in way 1, on both pools: 75%.
4. SimLingo: `neither way` 60%, `one way only` 30%, `both ways` 10%.
5. TF++: `one way only` 45%, `neither way` 30%, `both ways` 25%.
6. On UniAD at least one of the two L1 does not lie above 0: 75%.
7. World A gives `both ways` in fewer than 5% of the picked pools at SimLingo's size: 70%.

The second reader left the seven guesses as they were. The seventh is not blind any more: in his tries four of the five lines gave 0% to 5%, and the one with the most noise gave 10%.

## Changed by the second reader (2026-12-29, 04:11 PST, before any D73 program)

"Up" means that the change makes a word that suits the captions easier to get, or takes away one that does not. "Down" means the reverse.

| Change | Why | Direction |
|---|---|---|
| Support needs the dealt word of L1 in both ways, not only D66's word for L0. The sentence for `both ways` stands in the body only with support, and it gives both numbers | Lists that keep pairs together and know no type earn `both ways` in 95% and 42% of tries. The first version let the body say "stays above 0" without a word about this, and without the size | Down |
| Every joint word and size word stands beside its rate with equal signals and with a true lead. The first version did this above a limit of 5% for the good word and of 20% for `neither way`, and for `one way only` never | `one way only` changes the paper like a bad word, and a true lead of about the printed size earns it in up to 23% of tries at SimLingo's size. "In any line" had no meaning for world B | Up for bad words, down for good ones |
| `goes` must hold in both ways before the paper says that a lead hangs on the list rule | Way 2 alone says it in up to 40% of tries with a true lead | Up |
| The plan says that way 2 is the harder one, and why | A nested list has a lower highest score, so a true lead shrinks there too | Up, in the reading only |
| Within 0.003 of 0 the word follows most of 11 random streams and not seed 0 | One stream could decide a word | Either way |
| TF++: each version has its own L0, so C holds the list rule only. A size word needs both versions. L0 of version a is always in the body, and in the abstract if it does not lie above 0 | C mixed the list rule with the choice of failures. The number was printed, but no sentence depended on it | Down for TF++'s lead, either way for C |
| UniAD gets the main lists only, without the lists beside them | Each more total about two types narrows what they can be, and no word there could change | Neither |
| The count of 63 stays, and D73 is named beside it | The first version added one to it, but the paper counts only checks of the dev pool and fresh seeds there | Neither |
| The files decide if a pool has two versions | The plan stated for SimLingo and UniAD what nobody has checked | Neither |
| The side lists have versions, and "the other side of 0" is defined. The six groups are said to lean towards the captions | Two readings | Neither |
| TF++'s made-up pools get a list of drives to keep | Without one, two of the four intervals that TF++ must pass were not tried | Neither |
| No made-up descriptions. Noise, points, number of groups, random streams and number of pools are fixed | They were open, and the made-up words gave the captions a second signal | Down in the trial for way 2 |
| Each line needs 200 picked pools. Worlds C and D and two noise levels are new | With 400 pools a line had about 110 picked ones, and one more or less moved a rate by 1% | Neither |
| The abstract says "is not above 0", and the rates stand in Section 4.1 | There is no room for them. I kept this | Down |
| Names of pools and fields, ids as text, the public number of groups and descriptions | They were not in the plan. All files, folders and line numbers of the first version agree with the scripts | Neither |

**Looked at and left as it was.** UniAD gets `cannot tell` in every case, and its numbers go into the paper all the same. With six groups an L1 that is not above 0 counts and one above 0 does not (down, and wrong in at most 16% of the tries with 40 such pools or more at the sizes of SimLingo and TF++). TF++ must pass four intervals and SimLingo two (down for TF++). No bad word is held back (down). The totals that UniAD still prints do not give its two parts, because each new list brings two new unknown numbers and one mean of them. The dealt words depend on how the failing pairs lie, so they are not printed for it.

## Note after the check of the program (2026-12-29, 05:46 PST, before any test pool was read)

The plan above stays as it was. The check itself stands in `results/h21/d73-list-rule-test-pools/report.md`, section "The second reader's check". I compared the table "What each word changes in the paper" with every word that the program can print. All its sentences stand in the paper today. Three things were not said:

- **A pool that stops has no line in the table.** The program prints `stopped, nothing is printed` if D66's gate or check 1 or 5 fails, or if it crashes on that pool. This is not `cannot tell`. No sentence about that pool changes, and the two sentences that say "is not measured" stay true for it. The report names the pool and the reason.
- **Two sentences depend on an interval for which the program prints no word:** UniAD's two L1, and L0 of version a on TF++. Only the printed lower end tells whether it lies above 0. The program writes `-0.000` for an end just below 0 and `0.000` for one just above. An end of exactly 0 is not above 0 and would print as `0.000` too. In 240 made-up pools of UniAD's size, 34 of 720 lower ends of L0 and L1 printed as one of the two, and none was exactly 0.
- **The time was too low for D66's part.** On this laptop it took 31 and 33 seconds for three made-up pools and not about 20, and D73's part added 5. The limit of 30 minutes stays.

## Note: 1,000 tries in D66's part, and D75 after D73 (2026-12-29, 06:22 PST, before any test pool was read)

Nobody has run or been asked for the command yet. Its path and its two arguments stay, so that Chris is asked once. No word, limit or score of this plan changes.

- **D66's part runs 1,000 tries in its check 2** and prints the count of the first 200 beside it. The word there needs 36 of 1,000 in place of 11 of 200, by the same exact 95% interval (note at the end of D66's plan). "D66's own output, character for character" now means the output with 1,000 tries. D73's own numbers use no tries of this kind and do not change.
- **After D73's last line the program starts D75** (`docs/research/experiments/d75-log-rival-test-pools/protocol.md`), captions against the infraction log on the same pools. It is a plan and a look of its own. Its text comes last, so a fault in D75 can take nothing from D66's and D73's text.
- **D75 opens one file more for each pool,** the log's list of groups. If it is missing, D75 makes the list again from the feature files that D73 opens already. If that fails too, only D75's part of the pool is left out.
- **"Left out" above** named this question as one that needs its own plan. D75 is that plan.
- **Time, a guess:** three to five minutes on this laptop for everything. The job's limit of 30 minutes stays.

## Note: stops that name their files, by D75's second reader (2026-12-29, 07:50 PST, before any test pool was read)

No word, limit or score changes, and the text of pools without a fault is the same character for character.

- A stop that names no file now lists the pool's files, as in D66. Where D66 did not finish, D73 and D75 name those of their own files that are not there.
- **Two faults stopped a whole pool, although this plan wants less.** A feature file with fewer than two failing drives now fails check 2, so way 1 is read with the six groups. Descriptions that share no words fail check 3, so way 2 is `not read`.
- Check 3 also names the file that says which drive a description belongs to. If any of checks 2 to 4 fails, a last line lists all files that these checks compare, because the damaged one can be any of them.
- **"The program writes no file" is now true for Python's own cache files too.** Python would have written them into the clone of this repository, not into Chris's folders of results.
