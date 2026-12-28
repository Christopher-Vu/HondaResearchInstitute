# D64: do the descriptions follow the failure types without the words for the object?

**Post hoc and descriptive.** Written 2026-12-28 at 07:38 PST, after every score of the caption row was read, and committed alone before any D64 runner, group or score exists.
So far there are only word counts, and a timing of the grouping on made-up texts.
It diagnoses a fixed row. It chooses and tunes nothing, m23 stays frozen, and no locked word changes: H28 stays `not_shown`, H29 stays `replicates`.

## Words

- A **description** is the describer's text for one failing drive: what is ahead (`scene`), why the car failed (`reason`) and a short name (`mode`).
- The **caption row** is six runs in which a language model sorted those descriptions into at most ten groups by cause.
- The **object** is what Fail2Drive adds to a route to make an unseen situation, for example a deer or a row of cones. It defines the failure type.
- The **rest** is a description without the words for things and vehicles. A **unit** is a failure type that counts. A **pair** is a route with and without its object.
- The **matched share** is D63's: the failing pairs are dealt again to the units, 10,000 times, and only pairs with equally many failing drives trade places. The share is
  (deals in which the same list scores at least as high, plus 1) over (deals plus 1). A text **follows the types** if its list's matched share is 0.05 or less.
- A list's **margin** is its score minus its mean score over those deals.

## Question

Do caption groups match failure types only because the describer names the object, or does the rest of the description (the road, what the car did, the traffic) carry any of it?
No earlier check asks this. D63's deals break the object and the rest together. The synonym flags count group names and no score.

## Known before this was written

- **Every score of the caption row and of B3-behaviour** on these pools and on H29, and D63's shares. Captions alone on seeds 27 to 31 (D63 `results.json`, main deal, measured): score 0.167, dealt mean 0.111, 95th
  percentile 0.126. So their margin is 0.056, and **a text that keeps less than about a quarter of it will not be seen.** On seeds 27 to 29 that is a third, on seeds 30 and 31 a quarter.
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
| people | adult boy bystander child children figure girl human kid man men woman women |
| road site | arrow attenuator barrel barricade blockade blockage board bollard coned obstruction pylon roadblock work zone |
| props | advertisement bag bale banner bin brick canister cardboard cart case clothes clothesline container crate dirt dumpster figurine garbage gnome graffiti guitar hay item junk kiosk laundry machine mailbox mural painting panel photo planter playground print prop rubbish screen screenshot shelter shopping slide smiley snow statue straw suitcase trampoline trash trolley vending |
| blockers | ambulance fire firetruck hgv lorry semi sprinter trailer truck van |
| vehicles | automobile bus cab car convertible coupe crossover hatchback jeep limousine minivan motorbike motorcycle motorcyclist pickup police scooter sedan suv taxi tractor vehicle wagon audi bmw chevrolet cooper dodge ford lincoln mercedes mini nissan tesla toyota volkswagen vw |

- **Left in on purpose,** because they are ordinary road and driving words, although a type name or the synonym list has them: bad badly brake braking check dead double drive emerging end failed fully group hard hidden
  intersection junction lane lead low many obscured occluded of on oncoming opposite other over priority rear right road shoulder small solid stop stopped sudden to way yield.
- **Matching:** every word and its plural, on the stems of `agents.py` (`stems`), as the synonym flags do.
- **What is taken:** each listed word, and up to two words directly before it, stopping at a punctuation mark (`. , ; : ( )`) or a function word. This takes "large brown" with "deer". Function words are scikit-learn 1.9.0's
  English list without fire, bill, side, front, back and move, and with the pieces that a split contraction leaves (s, t, d, ll, re, ve, don, doesn, didn, isn, wasn, aren).
- **Vehicles go too,** because some types insert an ordinary car. A word rule cannot tell that car from traffic, so the main rest also loses the traffic's vehicles. One extra text keeps them.
- **The list was completed once.** I wrote it from the sources, then read which words occur in H28's two sets of descriptions (960 stems, each with only a count of texts beside it) and added about twenty nouns that it lacked for the same things. It does not change after this commit.

**Five texts per drive:** **full**; **object words** (only what the cut takes); **rest** (the main one); **rest with vehicles** (the last row of the table is not listed); **rest by clause** (every stretch between punctuation, "and",
"but" or "while" that holds a listed word is dropped whole).

| Pool (measured today, first descriptions) | Texts | Words per text | Object words | Rest | Rest with vehicles | Rest by clause |
|---|---:|---:|---:|---:|---:|---:|
| Seeds 27 to 31 | 315 | 87.3 | 13.7 | 73.5 | 80.9 | 23.6 |
| Seeds 27 to 29 | 188 | 86.9 | 13.9 | 73.0 | 80.3 | 23.5 |
| Seeds 30 and 31 | 127 | 87.8 | 13.5 | 74.3 | 81.7 | 23.6 |

## What leaks past the cut, and how that is measured

- **What the car or the object did because of the object:** stuck, swerved, crossing. The clause cut takes most of it, with much of the text. Its score is reported for this reason.
- **Telling details that do not stand directly before the noun.** One telling colour word stays in 10 of the 47 primary-pool texts that use it. The clause cut covers this too.
- **Synonyms.** On H28 I read the whole vocabulary. For H29 nobody has. The command prints the share of its content words that are neither listed nor in H28's vocabulary. Between H28's own two seed sets it is 1.7% and 2.7%.
- **The road.** Pairs of one type share the base scenario in 35% of cases, against 2% (code audit r56). That is not a leak. It is part of the rest, and the report must say so.

## The groups: one fixed rule, no language model

Each text becomes word weights (scikit-learn `TfidfVectorizer`: the stems above, words in at least 2 texts, `sublinear_tf`, other settings default, fit on that pool and text). `KMeans` with k = 10, `n_init` 10 and seeds 0 to 5 gives six
runs, as the caption row has. Groups are ranked by size, ties by the smallest salted id. The score is the median of the six runs. The rule is the same for every text and is not changed after any score. These groups are a tool, not a row:
they enter no comparison table.

**Random cut.** The null for "less text". Take stems in random order from the content words that are not listed, and delete each from every text, until as many words are gone as the main cut takes. The object words stay. 1,000 cuts a pool.

**The anchor: is this grouping close enough to the caption row?** On each pool, both must hold for the full text:

1. it follows the types (matched share 0.05 or less);
2. its margin is **at least half the caption row's**. Below half, the largest fall that could show is under half of what the question is about, so the pool is called **uninformative** and its word is `cannot tell`.

Also reported: full minus caption row with its interval, and how alike the lists are (adjusted Rand index, the mean over the 36 pairs of runs), beside how alike the caption row's own runs are (15 pairs). If the first is under half of the
second, the report speaks of "the descriptions" and never of "the caption row".

## Pools, score, numbers

H28's three pools as D62 loads them: seeds 27 to 31 (**decides**), 27 to 29, and 30 and 31. The last two add up to the first, so they are not further results. Units rule, locked rank-averaged score, scorer and pair bootstrap (2,000 draws, seed 0)
are used by import. The matched deals are D63's own (stream `[63, pool, 1]`). Top-10 is printed beside and decides nothing.

For each text and pool: its score, margin and matched share; its difference from the full text with the pair interval; its lead over B3-behaviour with the interval and the lead's matched share. For the rest also: the mean of the random cuts and the
**cut share**, (random cuts that score at or below the rest, plus 1) over 1,001. No number by failure type is made on any pool.

## The reading, fixed now

On seeds 27 to 31, first descriptions, locked score. The anchor must hold for the first three words.

| Word | When | The sentence |
|---|---|---|
| `object only` | the rest does not follow the types, its margin is under a third of the full text's, its cut share is 0.05 or less, and the object words follow the types | Without the words for things and vehicles the descriptions show no link to the failure types, and those words alone show one |
| `both` | the rest follows the types and its cut share is 0.05 or less | The descriptions show a link without the words for things and vehicles, and losing those words costs more than losing as many others |
| `rest carries it` | the rest follows the types and its cut share is above 0.05 | The descriptions show a link without the words for things and vehicles, and losing those words is not shown to cost more than losing as many others |
| `cannot tell` | anything else | This test cannot say, and the condition that failed is named |

- **After `both` and `rest carries it`** the report adds: "This link may be the road, or what the car did because of the object."
- **Note `same clause`:** the rest follows the types and the rest by clause does not. Then what is left may only be words about the object, or too little text.
- **Note `vehicles`:** the rest does not follow the types and the rest with vehicles does. Then vehicle words are enough, and nobody can say whether they mean the inserted car or the traffic.
- **The interval does not decide.** It asks about other pairs. If the interval of rest minus full includes 0, the report says that the fall is not shown for other pairs.
- One pool decides, so no correction is made for looking at several numbers. The other pools' words are printed beside it.

## Checks that can fail

| Check | If it fails |
|---|---|
| D62's gate on the three pools, and D63's three stored matched shares of the caption lead (0.4657, 0.0999, 0.0020) come back from the same deals | The loader, scorer or deal is wrong. Stop, report the failure only |
| In every text the taken and the kept words make up the full text in order, no listed stem is left in the rest, and each random cut takes at least as many words and no listed one | The cut is wrong. Stop |
| A second process gives the same groups | The numbers cannot be repeated. Stop |
| The anchor | `cannot tell` |
| **Swapped rests** (seeds 27 to 31, 500 tries, 999 deals each): every failing pair takes the rests of a random pair of the same role, so they still follow routes and know no type. The matched share is 0.05 or less in at most 8% of tries | The share fires too often on these groups. No word that says "the rest follows the types" is given: `cannot tell` |
| **The road is visible:** two drives of one pair share a rest group more often than in 95% of 1,000 random groupings of the same sizes | The grouping sees too little in the rest, so finding nothing means nothing: `object only` becomes `cannot tell` |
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

- **It prints totals only:** the check line, the numbers named above for each text, the anchor, the checks, the new-word share and the word. It never prints a type, route, group name, word or text, a count by word family, how the
  failing pairs split over the units, or how many distinct deals there are. A crash prints the kind of error and no message.
- **Check line:** 1194 routes, 340 failing, 5 units, 16 failing pairs; captions 0.165; lead +0.093 [0.035, 0.146]; its matched share 0.0005. If one differs, stop and read nothing.
- **The word** comes from the same table on this pool alone, with the same checks apart from the last two, and is published whatever it is. If the new-word share is above 5%, about twice the highest between H28's sets, synonyms may have passed: a word that says the rest follows the types becomes
  `cannot tell`.
- **It does not replace H28's word.** If the two words are equal, the text may say "on fresh drives of both models". If not, it gives both, each with its model, and makes no general claim. No test compares the two.

## Guesses

Anchor holds on seeds 27 to 31: 70%. Word there: `both` 40%, `object only` 20%, `rest carries it` 10%, `cannot tell` 30%. Same word from the second descriptions: 65%. The rest by clause follows the types: 35%. H29 gets the same word as H28: 45%.

## What this cannot show

- **How the language model used the text.** It was told to group by cause. Word groups may lean on the road more. A link in the rest shows that the description carries it, and not that the caption row used it.
- **That the rest carries nothing,** if the word is `object only`. A link under about a quarter of the captions' margin stays unseen.
- **That a link in the rest is about the failure.** It may be the road, or a trace of the object. The describer saw the object when it wrote every word.
- **What a describer would write if the object were not in the picture.** That needs new descriptions.
- Anything about the three test pools, whose descriptions are with Chris, or about new routes.

## Files and cost

`results/h21/d64-object-words/run.py`, `results.json`, `report.md`, `tests/test_d64_object_words.py`. No description, leftover word or group name is written to them. Laptop only, at most two processes, under 30 minutes, no language model call, no Savio.
D64 is one more look at H28's drives after its result (look 31, if code audit r56 is entered as the 30th).
