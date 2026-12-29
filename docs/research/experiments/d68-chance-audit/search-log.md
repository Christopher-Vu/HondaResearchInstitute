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

**Correction, 2026-12-29 01:29 PST.** An earlier version of this log said that only one model family was at hand. That was not checked, and it was wrong: a model of a second family can be used. The plan asks for readers of two families if that is possible. So a third reader of the second family now screens all 437 papers in the same way, and a paper goes on to the full text if **any** of the three does not say out. This can only add papers. The full-text round had been started and was stopped after a few minutes, before any answer was settled. From here on, reader B is the model of the second family. The numbers below are those of the first two readers and will be extended.

| Reader A | Reader B | Papers |
|---|---|---:|
| out | out | 347 |
| in or not sure | in or not sure | 84 |
| one says out, the other does not | | 6 |

- They agree on 431 of 437 (99%). By the plan, a paper on which they differ goes on to the full text. So 90 papers were left.
- One of the 90 is the example paper (reason 7). The readers were not given its name, so it was taken out when the screening was settled. **89 papers go on to the full text.**
- All 347 are out for reason 1 or 2. For 9 of them the two readers gave a different one of these two reasons.

## Fingerprints

SHA-256 of each private file followed by its own line of 32 random characters.

| File | Fingerprint |
|---|---|
| counts | `19f72b9014f142df3c8ba35d32c43c6f771795e3f298ed7d901021626a6ccc6c` |
| list of 437 papers, shuffled | `d2308a7df60ab1ae62364c9b5742379a962b79cf15e1f851a531fb7f410278ae` |
| reader A, first screening | `d934cb3b791467a05e7411e046f04131e68dc7b5203bc4bd552afc8b2def5920` |
| reader B, first screening | `7926dc6eb2c98e7797f74b56998c32c3e464d9774b43cf4ab6b15114ff4128a3` |
| first screening, settled | `ebca5d5c971a269f920956d60164e2ee323420d091ba5c61c0b507b1555cccf4` |
| reading order of the 89 papers | `be6c15126001c0f351df9c0b7ea0cf7344804f6375b1156c922272a102666532` |
