# D68: log of the search and of the first screening

Written 2026-12-29 01:24 PST. The plan is `protocol.md` beside this file, locked at 23:56 PST on 2026-12-28 (4b44cab3), before any search. This log holds counts and fingerprints only. The list of papers stays private until the numbers are checked and Jerry has agreed (part 8 of the plan).

## Search

All counts and fetches ran on 2026-12-29 between 00:00 and 01:17 PST. The counts were written down at 00:52, before the first title was fetched.

| String | arXiv | OpenAlex |
|---:|---:|---:|
| 1 | 23 | 42 |
| 2 | 14 | 31 |
| 3 | 3 | 27 |
| 4 | 19 | 20 |
| 5 | 143 | 92 |
| 6 | 11 | 43 |
| 7 | 14 | 7 |
| 8 | 16 | 36 |
| 9 | 6 | 15 |
| 10 | 0 | 9 |
| **All** | **249** | **322** |

- No string has more than 200 hits in a source, so no words were added and nothing was drawn at random.
- 572 hits were fetched, because string 2 gave 32 hits in OpenAlex when it was fetched 50 minutes later. After 135 doubles were dropped, **437 papers** are on the list.
- **Eight of the nine names that were known before are on the list.** The plan calls the search weak if fewer than six are.
- **Repairs of signs, no word changed.** On arXiv each phrase is written once for the title and once for the abstract. On OpenAlex the filter for exact words is used, because quotes mean the exact phrase in the plan. The usual filter also accepts other word endings. That choice was made before any title was seen, and nobody counted how much it changes.

## First screening, by title and abstract

Two language models of one family read all 437 papers, each alone.

**Correction, 2026-12-29 01:29 PST.** An earlier version of this log said that only one model family was at hand. That was not checked, and it was wrong: a model of a second family can be used. The plan asks for readers of two families if that is possible. So a third reader of the second family now screens all 437 papers in the same way, and a paper goes on to the full text if **any** of the three does not say out. This can only add papers. The full-text round had been started and was stopped after a few minutes, before any answer was settled. From here on, reader B is the model of the second family. The first table holds the first two readers, the second table adds the third.

| Reader A | Reader B | Papers |
|---|---|---:|
| out | out | 347 |
| in or not sure | in or not sure | 84 |
| one says out, the other does not | | 6 |

- They agree on 431 of 437 (99%). By the plan, a paper on which they differ goes on to the full text. So 90 papers were left.
- One of the 90 is the example paper (reason 7). The readers were not given its name, so it was taken out when the screening was settled. 89 papers were left with two readers.
- All 347 are out for reason 1 or 2. For 9 of them the two readers gave a different one of these two reasons.

**Third reader, second model family** (done 2026-12-29 01:35 PST, all 437 papers, without seeing the other answers):

| First two readers | Third reader | Papers |
|---|---|---:|
| both out | out | 344 |
| both out | not sure | 3 |
| left for the full text | in or not sure | 79 |
| left for the full text | out | 10 |
| the example paper | in | 1 |

The three papers in the second row are added and none is taken away. **So 92 papers go on to the full text.**

## Full texts, turns 1 to 30 of 92 (settled 2026-12-29, written 03:50 PST)

Reader A is a model of the first family and reader B a model of the second. Each read alone, in batches of ten in the shuffled order, and a third reader settled the papers on which the word or the reason differed. No score was written down and no chance level was computed.

| Settled answer | Papers |
|---|---:|
| **in** | **3** |
| out, reason 1 | 5 |
| out, reason 2 | 7 |
| out, reason 3 | 3 |
| out, reason 4 | 1 |
| out, reason 4c | 1 |
| out, reason 6: no public full text was found | 3 |
| out, reason 6b: a full text was found or is assumed only as a PDF, or behind a check against programs | 7 |

- The readers gave the same word and reason for 24 of 30 papers, and the same word (in or out) for 29. The third reader settled the other 6.
- **Ten of the 30 papers are out because their full text could not be read, and not because of what they contain.** Seven of them are out for reason 6b. By the plan a PDF is opened only after Jerry has said yes. After a yes, the papers with reason 6b are read again by both readers under the same rules, and this log says so.
- One of the three papers that are in is a close call: its second method is a variant of its own first one, and the rule does not say if a variant counts. Both readers let it in.
- One publisher's site answered with an error at every try. Papers that rest on this are looked at once more at the end of the round.

## Full texts, turns 31 to 60 of 92 (settled 2026-12-29, written 04:29 PST)

The same readers and the same rules.

| Settled answer | Papers | With turns 1 to 30 |
|---|---:|---:|
| **in** | **5** | **8** |
| out, reason 1 | 5 | 10 |
| out, reason 2 | 7 | 14 |
| out, reason 3 | 6 | 9 |
| out, reason 4 | 0 | 1 |
| out, reason 4c | 1 | 2 |
| out, reason 6 | 1 | 4 |
| out, reason 6b | 5 | 12 |
| together | 30 | 60 |

- The readers gave the same word for all 30 papers and the same word and reason for 24. The third reader settled the other 6.
- **16 of the first 60 papers are out because their full text could not be read** (reasons 6 and 6b).
- One of the five papers that are in is a close call like the one in turns 1 to 30: its methods share one grouping step and differ in what they feed into it. So 2 of the 8 papers that are in rest on counting variants as methods. The rule stays as it is, and the report will give the counts with and without such papers.

## Full texts, turns 61 to 90 of 92 (settled 2026-12-29, written 09:03 PST)

The same readers and the same rules.

| Settled answer | Papers | With turns 1 to 60 |
|---|---:|---:|
| **in** | **4** | **12** |
| out, reason 1 | 2 | 12 |
| out, reason 2 | 8 | 22 |
| out, reason 3 | 6 | 15 |
| out, reason 4 | 0 | 1 |
| out, reason 4c | 0 | 2 |
| out, reason 5 | 2 | 2 |
| out, reason 6 | 6 | 10 |
| out, reason 6b | 2 | 14 |
| together | 30 | 90 |

- The readers gave the same word for all 30 papers and the same word and reason for 29. The third reader settled the other one.
- **24 of the first 90 papers are out because their full text could not be read** (reasons 6 and 6b).
- **Two of the 12 papers that are in were seen before the plan was locked.** By the plan they do not count toward the main words. So the main words can rest on 10 papers so far, and they need at least 10 with a yes or a no. A paper that does not print what the arithmetic needs gives neither.
- One paper is out for reason 5 because its newest version shows the scores as bars, while older versions print them as numbers. The plan reads the newest version, so the answer stays. It is also one of the papers seen before the plan.
- One paper that is in rests on a table of the appendix that does not name its data set, and one rests on scores that are printed in running text.
- **Still to do in this step:** turns 91 and 92, one more try at the papers whose publisher's site answered with an error, and the one round of reference lists.

## Full texts, turns 91 and 92, and a second try (settled 2026-12-30, written 04:08 PST)

Turns 91 and 92 were read like the others. The seven papers whose publisher's site had answered with an error were tried once more by both readers, and the third reader settled two of them. No paper that was out is now in.

| Settled answer | All 92 papers |
|---|---:|
| **in** | **12** |
| out, reason 1 | 14 |
| out, reason 2 | 23 |
| out, reason 3 | 16 |
| out, reason 4 | 1 |
| out, reason 4c | 2 |
| out, reason 5 | 2 |
| out, reason 6 | 9 |
| out, reason 6b | 13 |

- The second try changed the reason of three papers: two from 6b to 1 and to 2, and one from 6 to 1.
- **22 of the 92 papers are out because their full text could not be read** (reasons 6 and 6b). For one of them a newer open version stands behind a check against programs, and the older version was read in its place.
- **One thing that went wrong.** During the second try, the publisher's site sent reader A the full text of all seven papers for a short time, although it marks them as closed. Reader A noticed this, deleted the pages and decided from the public abstracts. For one paper it had read the beginning of the text by then. Reader B did not get these pages.
- The search round stops here, at the end of the list, with 12 papers in. Two of them were seen before the plan.

## Reference lists of the 12 papers (closed 2026-12-30, written 04:08 PST)

- The 12 lists hold 586 entries. 114 of them have one of the plan's eight words in the title. Two programs by two agents gave the same entries for every paper.
- The 114 entries are 71 different papers. 20 of them are already on the list of 437. **So 51 new papers are left,** shuffled with the plan's seed [68, 2], at places 438 to 488.
- 20 of the 51 were first public before 2019, so they will be out for reason 6. The plan names no date for this step, but its rule for papers that are in has the date limit. Five have no abstract.
- The eight words are matched as they are written. "Blindspot" in one word and "slicing" are not matched, and nothing was added for them after they were seen.

**How the 51 are screened (written before any of them was screened).** Reader A is a model of the first family and reader B a model of the second. Each reads all titles and abstracts alone. A paper goes on to the full text unless both say out. The first screening had two readers of the first family beside the one of the second. The full texts are read in the shuffled order, in batches of ten, each settled before the next is opened, by the same rules and words as before. The round stops when 10 more papers are in, when 40 more full texts are read, or at the end of the list.


SHA-256 of each private file followed by its own line of 32 random characters.

| File | Fingerprint |
|---|---|
| counts | `19f72b9014f142df3c8ba35d32c43c6f771795e3f298ed7d901021626a6ccc6c` |
| list of 437 papers, shuffled | `d2308a7df60ab1ae62364c9b5742379a962b79cf15e1f851a531fb7f410278ae` |
| reader A, first screening | `d934cb3b791467a05e7411e046f04131e68dc7b5203bc4bd552afc8b2def5920` |
| reader B, first screening | `7926dc6eb2c98e7797f74b56998c32c3e464d9774b43cf4ab6b15114ff4128a3` |
| first screening, settled with two readers (replaced) | `ebca5d5c971a269f920956d60164e2ee323420d091ba5c61c0b507b1555cccf4` |
| reading order of the 89 papers (replaced) | `be6c15126001c0f351df9c0b7ea0cf7344804f6375b1156c922272a102666532` |
| third reader, first screening | `b9a4665819431cc4c3d1e6cbbcf2e68dc63ffc65f4e865cb2b5a0308ec544f8a` |
| first screening, settled with three readers | `ad1e1a1d4231080cbc533c90050df8afbc81bf0f0e2cd1c379470334f05d993f` |
| reading order of the 92 papers | `798d640deb90b8a8e83e1e3652a8c15c036f745d759952e4a9c2dfc08535287b` |
| full texts, turns 1 to 30, settled | `77f0db09fe7537cef1804034e3caf024a22cab5dd13fbeaf820afbb1befa30a2` |
| full texts, turns 31 to 60, settled | `4696eea037546e60ce712262eb9c1f9a5bb0c94d2d2632e55eb291a3406f839c` |
| full texts, turns 61 to 90, settled | `013e80791eaca57ae33e67dcd007f680cde0888b380ac944c1f06c62bc5ae12f` |
| full texts, turns 91 and 92, settled | `4e4f1a863ad7840cd81257eaf9ae16d9634453eac613a8ccc598ff66c3f75625` |
| second try, seven papers, settled | `3673b4a491db73638a3a1c062d0ca560d527ced98927f26cbcea8593f186c695` |
| 51 new papers from the reference lists, shuffled | `dcadc52849c87418a31b33c4cd25cc6d2c7e95abe7bc2343484267552525c908` |
