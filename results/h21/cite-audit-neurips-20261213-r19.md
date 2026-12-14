# Citation audit round 19: NeurIPS mock paper, 2026-12-13

Scope: the mock-paper edits from the r18 report commit (e1fe43c) to origin/main (20d1acd): review r24's 6be722b,
a463da3 and 1346f7e, merged in 20d1acd. Also r18's still-open items, a claims-to-sources sweep of the sections r18
did not sweep, the metadata of bib entries changed since r18, and the build.

Two sessions did this round. The first (`lw/20261213-214312-5697`) committed the skeleton (c6bdad9) and hit the
usage limit. The second (`lw/20261214-020418-27051`) merged it and did the rest. origin/main has moved to 725c6c9
since 20d1acd, but `git log 20d1acd..origin/main -- docs/mock-paper/ docs/paper/` is empty, so the paper is the
same. **Line numbers refer to `main.tex` at origin/main** (identical to 20d1acd) unless marked "new", which means this
round's last commit.

Status: in progress.

## Summary

## Task 1: r24's edits

`git diff e1fe43c origin/main -- docs/mock-paper/neurips/`. The `refs.bib` diff is empty. No printed line with
`\cite` was added or removed (0 of the changed non-comment lines contain `\cite`), so `main.tex` still has 39
citation commands, 46 uses and 38 keys, and every one of the 38 bib entries is cited. r24 changed 8 printed passages.
Each is listed below. Only four name an outside method, and each uses a citation that was already there.

| Line | Commit | Passage | Outside attribution | Evidence | Verdict |
|---|---|---|---|---|---|
| 357 | 6be722b, a463da3 | "running count reached at least 311 by 2026-12-13" | none | `VARIANTS.md:2844` on origin/main: "310 + 1 = 311 methods tried by this worker's count" | not an attribution |
| 680-685 | 6be722b | "A post hoc rescore of every two-seed subset finds m23's rise comes with seed 29 ... by paired intervals that exclude 0" | "paired intervals": the pair bootstrap, cited at L436 (`efron1979bootstrap`, `field2007bootstrapping`) | `results/h21/h27-seed-pairs/report.md:43-44`: "the 2.5th to 97.5th percentile over 2,000 pair-bootstrap draws"; :75: "Draw b gives both pools the same pair counts, so each cell is the per-draw difference"; :12-13: "Both paired differences against 27 + 28 have intervals wholly above 0: +1.52 [+0.31, +2.24] and +1.39 [+0.38, +1.78]"; :19: "shows no seed-29 rise: +0.19 [−0.20, +0.42] and −0.06 [−0.38, +0.30]" | **holds**. Same interval and same citations as the rest of the paper |
| 957 | 6be722b | `\raggedbottom` | none | layout only | not an attribution |
| 1221-1226 | 6be722b, 1346f7e | "puts the larger share of m23's rise on adding seed 29 ... it could not tell the seed from the pool size" | none | `results/h27/fixed-units/report.md` (the tag above it) | not an attribution |
| 1229-1244 | 6be722b, 1346f7e | seed-pairs paragraph: "paired differences have intervals above 0"; "m40, the infraction log and behaviour show no seed-29 rise with an interval above 0"; "seed 28's A5000 GPUs"; "the intervals hold groups fixed and lean low" | the pair bootstrap again (L436); the GPU name is hardware and needs no citation | report :14-15 ("A third seed adds nothing clear once seed 29 is in the pool. Three seeds minus 27 + 29 is −0.01 [−0.62, +0.63], and three seeds minus 28 + 29 is +0.11 [−0.17, +0.48]"); :116 ("no difference against 27 + 28 is wholly above 0"); :118 ("Seed 28 drove on A5000 GPUs"); :111-112 ("The three two-seed floors are 0.098, 0.099 and 0.101"); :122-124 ("m23 ranges from 1.27 to 2.79 ... 2.00, 1.64 and 1.86 ... Those are dev seeds, so the comparison is loose"); :132-133 ("Axes are fixed inside the bootstrap ... every bootstrap median is below its point") | **holds**. Concern 161 (seed 29's GPU type: report :118 says A40, the H27 protocol amendment at `protocol.md:126-134` says A5000) does not reach the printed sentence, which names seed 28 only |
| 1368-1369 | 1346f7e | "every BCa upper end rested on fewer than 10 of the 2,000 draws" | BCa, cited two lines above (L1366, `efron1987better`) | `results/h21/bca-floor/report.md:27-28`: "Every BCa upper end is flagged unstable. Its level is between 0.9990 and 1.0000, so it rests on fewer than 10 of the 2,000 draws" | **holds**. That BCa is Efron 1987's interval rests on its abstract and on Efron and Narasimhan 2020, as in r18 (primary text unreachable) |
| 1378-1379 | 1346f7e | "So at 50 pairs both corrections overcorrect for m23" | BCa and basic, cited at L1366-1367 | `results/h21/interval-calibration/report.md:138-139`: "Whether m23's overcorrection holds at 100 pairs is **not tested**" | **holds** |
| 1484-1486 | 1346f7e | "m23 is near 1 on every single seed, fresh seeds 27 and 28 included (0.93 and 1.32)" | none | `results/h21/per-seed-floor/report.md` (the tag above it) | not an attribution |

**The merge kept both rounds' edits.** 20d1acd's first parent (4943036) carries r18, and its second (de9cb7b) carries
r24; their merge base is f482bef. `git show --remerge-diff 20d1acd` reports no conflict in `main.tex` or `refs.bib`,
only in the binary PDF. Checked line by line: all 36 lines that r18 added to `main.tex` and `refs.bib` (against
f482bef) are in 20d1acd, and none of the 13 lines it removed are; all 43 lines that r24 added are in 20d1acd, and none
of the 14 it removed are. The nearest pair of edits is r18's BCa fix at L1333 and r24's "every BCa upper end" at L1368,
35 lines apart; both are present. The merged PDF (blob 7af6fa5) is neither parent's PDF but a rebuild made at
21:42 PT, and its text has both rounds' phrases: r18's "pruned its decoder", "Gupta et al. [2026]", "bias-corrected
and accelerated (BCa)" (across a line break) and the new slice-discovery sentence; r24's "every BCa", "So at 50
pairs", "fresh seeds 27 and 28" and "at least 311". Task 5 checks that this PDF matches a fresh build of the source.

## Task 2: r18's open items

## Task 3: claims-to-sources sweep

## Task 4: metadata of new or edited bib entries

## Task 5: build

## Still open

## Commands
