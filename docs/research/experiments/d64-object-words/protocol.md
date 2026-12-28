# D64: do the descriptions follow the failure types without the words for the object?

**Post hoc and descriptive.** Written 2026-12-28 at 07:38 PST, after every score of the caption row was read, and committed alone before any D64 runner, group or score exists.
So far there are only word counts, and a timing of the grouping on made-up texts. **A critic corrected it at 07:50 PST**, still before any runner, group or score ("Changes before the run", at the end).
It diagnoses a fixed row. It chooses and tunes nothing, m23 stays frozen, and no locked word changes: H28 stays `not_shown`, H29 stays `replicates`.

## Words

- A **description** is the describer's text for one failing drive: what is ahead (`scene`), why the car failed (`reason`) and a short name (`mode`).
- The **caption row** is six runs in which a language model sorted those descriptions into at most ten groups by cause.
- The **object** is what Fail2Drive adds to a route to make an unseen situation, for example a deer or a row of cones. It defines the failure type.
- The **rest** is a description without the words for things and vehicles. A **base twin** is the same route without its object. A **unit** is a failure type that counts. A **pair** is a route with and without its object.
- The **matched share** is D63's: the failing pairs are dealt again to the units, 10,000 times, and only pairs with equally many failing drives trade places. The share is
  (deals in which the same list scores at least as high, plus 1) over (deals plus 1). A text **follows the types** if its list's matched share is 0.05 or less.
- A list's **margin** is its score minus its mean score over those deals.

## Question

Do caption groups match failure types only because the describer names the object, or does the rest of the description (the road, what the car did, the traffic) carry any of it?
No earlier check asks this. D63's deals break the object and the rest together. The synonym flags count group names and no score.

## Known before this was written

- **Every score of the caption row and of B3-behaviour** on these pools and on H29, and D63's shares. Captions alone on seeds 27 to 31 (D63 `results.json`, main deal, measured): score 0.167, dealt mean 0.111, 95th
  percentile 0.126. So their margin is 0.056, and **a text that keeps less than about a quarter of it will not be seen.** On seeds 27 to 29 that is a third, on seeds 30 and 31 a quarter.
- **What the car did follows the types with no words at all.** B3-behaviour groups drives by speeds and infractions. On seeds 27 to 31 it scores 0.147 against a dealt mean of 0.096, so its margin is 0.051, nearly the captions' 0.056, and at most
  55 of 10,000 matched deals reach it on H28's pools (D63 `results.json` and report, measured). A rest that says what the car did may therefore follow the types too. That alone is no news, and the report must say so.
- **Those margins use D63's main deal.** D64 uses its matched deal, whose margins for one list alone are not stored. The run prints them.
- **Word counts follow types when the types are given.** With labels, a classifier on word counts of SimLingo's test-pool captions gets the type right for 81% of 135 drives, against 64% on telemetry (`docs/JOURNAL.md`, measured).
- **34 of 59, 36 of 60 and 34 of 56 group names** match a type synonym (`results/h28/report.md`).
- **From the stored descriptions I counted words and nothing else** (table below). I read eight of them. I made no group, and joined nothing to a type, route or score. I did know which types are units. The word list covers all 17 types.

## The cut, fixed here

The list comes from three public sources: the 17 type names, the frozen synonym list of `docs/prereg-views.md` (tagged 2026-11-19), and what the routes with the unseen situation place on the road
(`configs/rollout/f2d-all.xml`: walkers, animals, props, blocking vehicles), with everyday nouns for each. The runner reads the list from this table.

| Family | Words |
|---|---|
| names | animal barrier billboard block blocked blocker box closure concrete cone construction cow creature crowd custom debris deer dog horse image impassable object obstacle painted parked parking passable pedestrian people permutation person picture poster roadwork sign sticker structure unusual walker wall wildlife worker |
| animals | alligator bear bird bison boar buffalo bull camel cat cattle crocodile donkey elephant elk fox giraffe goat hippo hippopotamus kangaroo lion livestock monkey moose pig rabbit reindeer rhino rhinoceros sheep tiger wolf zebra |
| people | adult boy bystander child children figure girl human kid man men woman women cyclist bicycle bicyclist bike biker rider |
| road site | arrow attenuator barrel barricade blockade blockage board bollard coned obstruction pylon roadblock work zone |
| props | advertisement bag bale banner bin brick canister cardboard cart case clothes clothesline container crate dirt dumpster figurine garbage gnome graffiti guitar hay item junk kiosk laundry machine mailbox mural painting panel photo planter playground print prop rubbish screen screenshot shelter shopping slide smiley snow statue straw suitcase trampoline trash trolley vending |
| blockers | ambulance fire firetruck hgv lorry semi sprinter trailer truck van |
| vehicles | automobile bus cab car convertible coupe crossover hatchback jeep limousine minivan motorbike motorcycle motorcyclist pickup police scooter sedan suv taxi tractor vehicle wagon audi bmw chevrolet cooper dodge ford lincoln mercedes mini nissan tesla toyota volkswagen vw |
| giveaways | walk step stepped jacket shirt pictured real fooled taper |

- **Two cuts.** The **strict** cut lists every row and makes the main rest. It is used to say yes: what is left after it is hard to call the object. The **lenient** cut leaves out the row `vehicles`, and never takes a word of the next point
  or adjacent approaching crossing following left merging moving overtaking passing slow slower static stationary traffic turning as a word before the noun. It is used to say no: if a link shows after it, `object only` is not given.
- **Giveaways** are words that are no thing, but that hardly occur without one (only people and animals walk, and a road is called "real" beside a painted one).
- **Left in on purpose,** because they are ordinary road and driving words, although a type name or the synonym list has them: bad badly brake braking check dead double drive emerging end failed fully group hard hidden
  intersection junction lane lead low many obscured occluded of on oncoming opposite other over priority rear right road shoulder small solid stop stopped sudden to way yield. They are never listed. But the strict cut takes them where they stand right before a listed word: 128 of 231 uses of
  "oncoming", 49 of 58 of "lead", 47 of 276 of "road" and 26 of 1,059 of "lane" (seeds 27 to 31). So the strict rest keeps the road and what the car did, and **loses most of the traffic**.
- **Matching:** every word of the table is one entry ("work" and "zone" too), with its plural: -s, also -es after s, x, ch and sh, and -ies for a consonant and y. Both sides pass `stems` of `agents.py`, which alone would miss "boxes" and "buses".
- **What is taken:** each listed word, and up to two words directly before it, stopping at a punctuation mark (`. , ; : ( )`) or a function word. This takes "large brown" with "deer". Function words are scikit-learn 1.9.0's
  English list without fire, bill, side, front, back and move, and with the pieces that a split contraction leaves (s, t, d, ll, re, ve, don, doesn, didn, isn, wasn, aren).
- **Vehicles go too,** because some types insert an ordinary car. A word rule cannot tell that car from traffic, so the main rest also loses the traffic's vehicles. The lenient cut keeps them.
- **The list was completed once.** I wrote it from the sources, then read which words occur in H28's two sets of descriptions (960 stems, each with only a count of texts beside it) and added about twenty nouns that it lacked for the same things. The critic added six riders' words and the giveaways, from the same texts and with no type or score. It does not change after the critic's commit.

**Five texts per drive:** **full**; **object words** (only what the strict cut takes); **rest** (the main one); **rest with traffic** (the lenient cut); **rest by clause** (every stretch between punctuation, "and",
"but" or "while" that holds a word of any row is dropped whole). A text that is left empty, as 9 of the 315 are after the clause cut, is a row of zeros.

| Pool (measured today, first descriptions) | Texts | Words per text | Object words | Rest | Rest with traffic | Rest by clause |
|---|---:|---:|---:|---:|---:|---:|
| Seeds 27 to 31 | 315 | 87.3 | 14.0 | 73.3 | 81.4 | 23.2 |
| Seeds 27 to 29 | 188 | 86.9 | 14.1 | 72.8 | 80.9 | 23.1 |
| Seeds 30 and 31 | 127 | 87.8 | 13.7 | 74.1 | 82.2 | 23.3 |

## What leaks past the cut, and how that is measured

- **What the car or the object did because of the object:** stuck, swerved, crossing. The clause cut takes most of it, with much of the text. Its score is reported for this reason.
- **Telling details that do not stand directly before the noun.** One telling colour word stays in 10 of the 47 primary-pool texts that use it. The clause cut covers this too.
- **Synonyms.** On H28 I read the whole vocabulary. For H29 nobody has. The command prints the share of its content words that are neither listed nor in H28's vocabulary. Between H28's own two seed sets it is 1.7% and 2.6%.
- **The road.** Pairs of one type share the base scenario in 35% of cases, against 2% (code audit r56). That is not a leak. It is part of the rest, and the report must say so.
- **The listed words name ordinary things too.** Of the 98 failing base-twin drives on seeds 27 to 31, which have no unseen object, 63% have a listed word that is no vehicle, most often for cones, trailers or signs. So `object only` speaks of words for things,
  and not of the unseen object alone.

## The groups: one fixed rule, no language model

Each text becomes word weights (scikit-learn `TfidfVectorizer`: the stems above, words in at least 2 texts, `sublinear_tf`, other settings default, fit on that pool and text). `KMeans` with k = 10, `n_init` 10 and seeds 0 to 5 gives six
runs, as the caption row has. Groups are ranked by size, ties by the smallest salted id. The score is the median of the six runs. The rule is the same for every text and is not changed after any score. These groups are a tool, not a row:
they enter no comparison table.

**Random cut.** The null for "less text". Take stems in random order from the content words that are not listed, and delete each from every text, until at least as much **weight** is gone as the strict cut takes: the mean over texts of the lost share
of the squared word weights (`TfidfVectorizer` fit on the full texts). The object words stay. 1,000 cuts a pool. The groups see weights and not words: on seeds 27 to 31 the strict cut takes 0.247 of the weight, and random cuts of as many
words only 0.210 (60 cuts, measured).

**The anchor: is this grouping close enough to the caption row?** On each pool, both must hold for the full text:

1. it follows the types (matched share 0.05 or less);
2. its margin is **at least half the caption row's**. Below half, the largest fall that could show is under half of what the question is about, so the pool is called **uninformative** and its word is `cannot tell`.

Also reported: full minus caption row with its interval, and how alike the lists are (adjusted Rand index, the mean over the 36 pairs of runs), beside how alike the caption row's own runs are (15 pairs). If the first is under half of the
second, the report speaks of "the descriptions" and never of "the caption row".

## Pools, score, numbers

H28's three pools as D62 loads them: seeds 27 to 31 (**decides**), 27 to 29, and 30 and 31. The last two add up to the first, so they are not further results. Units rule, locked rank-averaged score, scorer and pair bootstrap (2,000 draws, seed 0)
are used by import. The matched deals are D63's own (stream `[63, pool, 1]`, pools numbered as in D62, and 5 for H29 as in D63). D64's own streams are `[64, pool, n]`: n = 0 random cuts, 1 deals as the truth, 2 half strength, 3 the road. Top-10 is printed beside and decides nothing.

For each text and pool: its score, margin and matched share; its difference from the full text with the pair interval; its lead over B3-behaviour with the interval and the lead's matched share. For the rest also: the mean margin of the random cuts and the
**cut share**, (random cuts with a margin at or below the rest's, plus 1) over 1,001. Margins are compared and not scores, because a cut also changes the sizes of the groups, and with them the dealt mean. No number by failure type is made on any pool.

**Likeness: two reads without groups.** Ten groups may miss a link that the words hold, and a rest may hold a trace of the object. The likeness of two pairs is the mean cosine between the word weights of their failing drives.
A deal's value is the mean likeness over all couples of pairs in one unit, and its share comes from the same matched deals.

1. **Rest likeness:** the strict rests of the failing drives with the object.
2. **Twin likeness:** the strict rests of the failing base-twin drives, each twin in its pair's unit. The describer never saw the unseen object there. So a link is the road, the traffic, or what the car did on that road, and no trace of the object. Both routes
   fail in 36 pairs on seeds 27 to 31, 28 on 27 to 29 and 25 on 30 and 31 (counted by role, without types). With under 10 such pairs in the units it is not read.

## The reading, fixed now

On seeds 27 to 31, first descriptions, locked score. The anchor must hold for every word but the last.

| Word | When | The sentence |
|---|---|---|
| `both` | the rest follows the types and its cut share is 0.05 or less | Groups made without the words for things and vehicles show a link to the failure types, and losing those words costs more than losing as much other text |
| `rest follows` | the rest follows the types and its cut share is above 0.05 | Groups made without the words for things and vehicles show a link, and losing those words is not shown to cost more than losing as much other text |
| `vehicles or traffic` | the rest does not follow the types and the rest with traffic does | The link shows only if the words for vehicles and words like "stopped" and "oncoming" beside a thing stay in. Nobody can say whether they mean the inserted object or the traffic |
| `object only` | neither the rest nor the rest with traffic follows the types; the rest's margin is under a third of the full text's; its cut share is 0.05 or less; the object words follow the types; the half-strength check passes | Groups made without the words for things and vehicles show no link, and groups made from those words alone show one |
| `cannot tell` | anything else | This test cannot say, and the condition that failed is named |

**Fixed additions.** They change no word.

- **After `both` and `rest follows`:** the rest's margin beside B3-behaviour's, with "a list that uses no words follows the types too". Then the twin likeness. Share 0.05 or less: "Descriptions of the same routes without the object are also alike within a type. So the road,
  the traffic or what the car did there can make such a link without a trace of the object." Above 0.05, or not read: "Nothing here tells the road from a trace of the object."
- **The rest by clause** counts one way only. If it follows the types as well, the link does not hang on words that stand beside the object. If it does not, nothing follows, because three quarters of the text are gone.
- **After `object only`:** the rest likeness. Share 0.05 or less: "The rest still holds a link, but ten word groups do not pick it up."
- **If the anchor fails,** both likeness shares are still printed, as a read of the descriptions and not of the caption row or of any groups.
- **The lead, on H29.** The open question asks why captions *win*. On seeds 27 to 31 their own lead is not shown (+0.021 [-0.027, 0.062]), so there is no win to explain there. On H29 (and beside it on seeds 30 and 31, where the captions' lead is above 0 and which decide nothing), if the full text's lead over B3-behaviour has an interval above 0 and a
  matched share of 0.05 or less, the rest's lead is read by the same two conditions: `lead without the object words`, or `lead not shown without them`. If the full text's lead does not meet them: `lead cannot be read`.
- **The interval does not decide.** It asks about other pairs. If the interval of rest minus full includes 0, the report says that the fall is not shown for other pairs.
- One pool decides, so no correction is made for looking at several numbers. The other pools' words are printed beside it.

## Checks that can fail

| Check | If it fails |
|---|---|
| D62's gate on the three pools, and D63's three stored matched shares of the caption lead (0.4657, 0.0999, 0.0020) come back from the same deals | The loader, scorer or deal is wrong. Stop, report the failure only |
| In every text the taken and the kept words make up the full text in order, no listed stem is left in the rest, and each random cut takes at least as much weight and no listed word | The cut is wrong. Stop |
| A second process gives the same groups | The numbers cannot be repeated. Stop |
| The anchor | `cannot tell` |
| **Deals as the truth** (D63's C1 on the rest's list): 1,000 fresh matched deals stand in for the units, and at most 7% get a share of 0.05 or less | It must come out right by design, so it tests the code only. Stop |
| **Half strength:** in each of 1,000 tries a random half of the pairs in the units is dealt among itself, and the others keep their unit. The full text's list still gets a share of 0.05 or less in at least 80% of tries. The mean margin of the tries is printed too | A link about half as strong would often be missed: `object only` becomes `cannot tell`. The rate is printed beside `object only` in any case |
| **The road is visible:** a drive with the object and a base-twin drive of the same pair share a rest group more often than in 95% of 1,000 random groupings of the same sizes | The grouping sees too little of the road in the rest, so finding nothing means nothing: `object only` becomes `cannot tell` |
| K-means seeds 6 to 11 give the same word | The word hangs on an arbitrary seed: `cannot tell` |
| H28's second descriptions give the same word | The word stays, and the first paragraph says that it depends on the set of descriptions |
| A second reader's own program gives the same scores, shares and word | The difference is explained before anything is landed |

## H29's private drives: the command and its rule

For the main session only, **once**, after this file, the runner and H28's results are public. It writes no file.

```bash
export OMP_NUM_THREADS=2 PYTHONPATH=src; D=~/autoresearch-local/data/results/h29
/opt/miniconda3/bin/python results/h21/d64-object-words/run.py --pool $D/pool/manifest.json $D/pool/routes.jsonl --texts $D/a1/h29/groups.json \
  --mapping $D/pool/mapping.json --caption $D/a1/axes.json --rival $D/pool/b3_behaviour.json --known-words ~/autoresearch-local/data/results/h28-captions
```

- **It prints totals only:** whether the check line is equal, the numbers named above for each text, the anchor, the checks, the new-word share, the word and the lead's word. It never prints a type, route, group name, word or text, a count by word family, how the
  failing pairs split over the units, or how many distinct deals there are. A crash prints the kind of error and no message.
- **Small shares are cut off.** Every share from deals is printed with three decimals, and as "0.001 or less" below that. No count of deals is printed. Several texts share the same deals, so equal smallest shares would show how often a deal gives the real units back, and
  with it about how many distinct deals there are. The twin read prints its share or "not read", and no number of pairs. D63's `another_pool` is not called, because its first line prints the split over the units.
- **A test runs this command on a made-up pool** with marked type names, route ids, group names and words, once to the end and once into a crash, and fails if one of them is in the output.
- **Once** means one run that prints a number. A run that stops before that may be repaired and repeated, and the report says so.
- **Check line:** 1194 routes, 340 failing, 5 units, 16 failing pairs; captions 0.165; lead +0.093 [0.035, 0.146]; its matched share 0.0005. The program compares them itself, prints only "equal" or "not equal", and stops if one differs.
- **The word** comes from the same table on this pool alone, with the same checks apart from the last two, and is published whatever it is. If the new-word share is above 5%, about twice the highest between H28's sets, synonyms may have passed: `both` and `rest follows` become
  `cannot tell`, and so does `lead without the object words`.
- **It does not replace H28's word.** If the two words are equal, the text may say "on fresh drives of both models". If not, it gives both, each with its model, and makes no general claim. No test compares the two.

## Guesses

Anchor holds on seeds 27 to 31: 70%. Word there: `both` 40%, `object only` 20%, `rest carries it` 10%, `cannot tell` 30%. Same word from the second descriptions: 65%. The rest by clause follows the types: 35%. H29 gets the same word as H28: 45%.
These are the author's, for the first draft's table (its `rest carries it` is now `rest follows`). The critic's for the new one: `both` 35%, `rest follows` 20%, `vehicles or traffic` 8%, `object only` 7%, `cannot tell` 30%. Twin likeness 0.05 or less: 55%.

## What this cannot show

- **How the language model used the text.** It was told to group by cause. Word groups may lean on the road more. A link in the rest shows that the description carries it, and not that the caption row used it.
- **That the rest carries nothing,** if the word is `object only`. A link under about a quarter of the captions' margin stays unseen by the groups. The rest likeness may see it.
- **That a link in the rest is about the failure.** It may be the road, or a trace of the object. The describer saw the object when it wrote every word, except for the base twins.
- **What a describer would write if the object were not in the picture.** That needs new descriptions.
- Anything about the three test pools, whose descriptions are with Chris, or about new routes.

## Files and cost

`results/h21/d64-object-words/run.py`, `results.json`, `report.md`, `tests/test_d64_object_words.py`. No description, leftover word or group name is written to them. Laptop only, at most two processes, under 30 minutes, no language model call, no Savio.
D64 is one more look at H28's drives after its result (look 31, if code audit r56 is entered as the 30th).

## Changes before the run

Made by a critic at 07:50 PST, in the second commit. The critic rebuilt the cut from the first draft and got its counts (87.3 and 13.7 words), read short stretches around words that the cut leaves, counted failing drives by role, and timed the scorer on random
groups without printing a score. No group was made from a description, no type was joined to a text, and no new score was seen.

| What was wrong | Evidence | Now |
|---|---|---|
| **A yes was half known.** B3-behaviour has no words and follows the types with nearly the captions' margin. The draft did not say so | D63: 0.051 against 0.056 | Stated, and printed beside the rest's margin |
| **A yes could not tell the road from a trace of the object** | The draft's sentence named both and tested neither | The twin likeness: same routes, no object, nothing to leave a trace |
| **The rule took words that the plan said it keeps,** and with them most of the traffic | 128 of 231 "oncoming", 49 of 58 "lead" | Two cuts: strict for a yes, lenient for a no |
| **Names slipped through** | The stems miss plurals in -es; cyclists were not listed; some words occur only with an object | Plural rule, six words, nine giveaways |
| **`object only` was given even if vehicle words were enough** | The draft's note `vehicles` said so beside the word | A word of its own, `vehicles or traffic` |
| **`rest carries it` claimed too much.** It rests on a cost that is not shown | The draft's own condition | Renamed `rest follows` |
| **The random cut was too mild** and compared scores of lists with other group sizes | It took 0.210 of the weight, the real cut 0.247. That leans to `both` | Equal weight, margins compared |
| **Two checks could not fail.** If pairs swap their rests at random, every pair is alike, which is all that the share needs. So about 5% comes out by design. Two drives of one pair share the object as well as the road, so they group together without the road | Code audit r56 says the same of D63's C3 | The first is now called a code test. Half strength is new. The road check compares a drive with the object and its base twin |
| **The question asks why captions win,** and the draft read no lead | H28's own lead is not shown | A fixed read of the lead on H29 |
| **The private command could show how many distinct deals there are,** through equal smallest shares | Code audit r56 keeps that floor for the private reader | Shares cut off at 0.001, the check line compared inside, a test on a made-up pool |

**Left as it was:** the pools, the deciding pool, the score, the deals, the grouping, the anchor and its limits, 1,000 cuts, and H29's rule that its word does not replace H28's.
