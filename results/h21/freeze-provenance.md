# Freeze provenance of SimLingo dev seeds 24, 25 and 26

Read-only audit, 2026-12-09, for review r6 concern 42 and r7's open item. Question: before tag `f2d-freeze-1`
(2026-11-16 23:03:05 -0800), did any person or script read outcome data (route outcomes, failure labels, scores)
for SimLingo dev seeds 25 or 26? No new computation of any score. Times are Pacific (-0800) unless marked UTC.
**V** = verified, with its source. **U** = unverified.

## Verdict

| Seed | Verdict | Short reason |
|---|---|---|
| 24 | **Seen before the freeze** | Its outcomes were read on 2026-11-11, and every H21 replication row the freeze used was scored on it (V). |
| 25 | **Cannot tell** whether outcomes were read. **Not used** by the selection. | No score on seed 25 entered the freeze (V). Its drives were queued 6 h before the tag, and no record says when they ended or who opened them (U). |
| 26 | **Cannot tell**, same as seed 25. **Not used** by the selection. | Same evidence as seed 25. |

What is settled:

- **No score on seed 25 or 26 entered the selection of m23 or m40 (V).** Every row the freeze record cites is on
  Chris's sprint pool (seeds 101-106) or on H21, which is seed 24 only (`VARIANTS.md:122`, `:690`, `:703-709`;
  `CONFLICTS.md:832-835`; `docs/prereg-fail2drive.md:191-195`, `:212-217`). No commit before 2026-11-19 10:31
  contains a seed-25 or seed-26 outcome (pickaxe and regex searches in the Commands section).
- **m23 and m40 were defined before seeds 25 and 26 could have been driven to completion, with near certainty (V for
  the times, U for the bound).** m23's row was committed at 18:33 (`1ef3d46`) and m40's at 18:47 (`36f3d16`). The
  arrays were queued at about 17:00. The logged drive time alone is 22.1 h for seed 25 and 20.3 h for seed 26
  (measured, sum of `duration_system` in the `routes.jsonl` files). At 20 tasks at once, that is at least about 1.1 h
  and 1.0 h per array, before any queue wait, simulator staging, or the `afterany` scoring job. So the *definitions*
  of m23 and m40 almost certainly predate any seed-25/26 outcome. The *choice* of the two at 23:03 does not.
- **j09 cannot have seen seeds 25 or 26 (V).** `j09_hmm.py` was last changed on 2026-11-15 21:01 (`f41f1ca`), before
  the seed-25/26 configs existed (`a3d2a16`, 2026-11-16 16:59). The H21b j09 rows run it at its defaults
  (`VARIANTS.md` H21b table). This answers the "when j09 was built" limit in `two-seed-floor/report.md`.

What is not settled, and why:

- **When the drives ended (U).** No committed file records the end time of arrays 41405003 and 41405006 or of
  scoring jobs 41405007 and 41405008. `routes.jsonl` and the caches hold no wall-clock time (checked: the fields are
  durations, and `cache.npz` `meta` holds only outcome fields). The local copies were born on 2026-11-19 at 10:29 to
  10:30 (`stat`), which bounds only this laptop's copies. **Savio is not reachable from this worker.** It would settle
  the main point: `sacct -j 41405003,41405006,41405007,41405008 --format=JobID,Submit,Start,End,State` and the
  modification times of the route folders and `routes.jsonl` in Jerry's Savio checkout. If every drive task ended
  after 2026-11-16 23:03, the verdict for seeds 25 and 26 becomes "not seen" without needing anyone's memory.
- **Who read what (U).** Even if the drives ended before the tag, no record shows a read. Indirect evidence points
  against a read. None of it proves the negative:
  - At 18:34 Chris's agent wrote "our account can't read the H21 caches" in Jerry's checkout (issue 9, comment
    6936238776). The H21b outputs went to the same checkout (comment 6934399140). Chris chose the finalists.
  - At 19:04 Jerry's agent wrote that it would rerun the leads on seeds 24-26 "when H21b lands" (comment 6936770231).
  - At 23:11, after the tag, Jerry's journal still listed the seeds 24-26 run as waiting "once those caches are
    copied over" (`docs/JOURNAL.md:1300-1306`, `49c9c70`).
  - `docs/STATUS.md` said "H21b queued" at the tag commit and every later commit up to `090f0fa`
    (2026-11-19 02:30), with no later state written.
  - Against this: by 2026-11-18 18:19 Chris's side could read the H21b route folders and did ("we read the H21b seed
    25/26 route folders by path", comment 6997678146). When that access began is not recorded.
- **Only Jerry or Chris can close this,** in their own words, together with the `sacct` times.

So the label "in-sample" is wrong for seeds 25 and 26 as the reports use it ("m23 was selected with them visible").
The selection did not use them. Whether they were "visible" is unknown. They should be labelled "dev, outside the
finalists' selection scores; whether their outcomes were seen before the freeze is unrecorded". For any row built
after 2026-11-19 (query-mean, img-mean-allseq, caption, j16 onward), all three seeds are in-sample (V: the caches
reached the method side on 2026-11-19, `docs/JOURNAL.md:1150-1157`).

## Timeline

Seed 24 entries are context; the question is seeds 25 and 26.

| When (PT) | Event | Seeds | Source | Status |
|---|---|---|---|---|
| 2026-11-04 14:09, 11-05 17:43 | Fail2Drive screen configs set traffic seed 24 | 24 | `bb25a2d`, `76d25a7`; `configs/rollout/f2d-repro-screen.yaml:33`, `f2d-screen-full.yaml:33` | V |
| 2026-11-06 00:01 | SimLingo test pool (the search's main pool) built on seeds 101-106 | none of 24-26 | `f2edce9`; `configs/rollout/f2d-test-simlingo-s101.yaml:1,29` | V |
| 2026-11-07 03:00 | H21 locked: all 100 pairs, seed 24 | 24 | `b4d6d4c`; `configs/rollout/f2d-all.yaml:34` | V |
| 2026-11-11 17:08 | H21 outcomes read and reported | 24 | `597d679` | V |
| 2026-11-12 to 11-13 | H22 to H26 read H21's categories | 24 | `f6483eb`, `209241d`, `9735a61`; `VARIANTS.md:122-127` | V |
| 2026-11-15 to 11-16 16:26 | j rows and the first replication of the leads scored on H21 (`results/savio/f2d-all/cache.npz`, job 41402579) | 24 | `5f23700` … `b08e078`; `VARIANTS.md:304`, `:323`, `:353` | V |
| 2026-11-16 15:29 | Local seed-24 cache born (job 41402579) | 24 | `stat` of `data/results/savio/f2d-all/cache.npz` | V |
| 2026-11-16 16:59 | H21b configs for seeds 25 and 26 committed: route lists only, no outcomes | 25, 26 | `a3d2a16`; `configs/rollout/f2d-h21b-s25.yaml:29` | V |
| 2026-11-16 17:00 | Arrays 41405003 (s25) and 41405006 (s26) queued, scoring 41405007/8 `afterany`; outputs in Jerry's checkout, copies to Chris "on request" | 25, 26 | `71cf60a`; `docs/JOURNAL.md:1491-1493`; `docs/STATUS.md:442`; issue 9 comment 6934399140 (01:00:13 UTC) | V |
| 2026-11-16 18:33 | Amendment A2 tagged; m23 row defined on the sprint pool | none | `1ef3d46`; tag `f2d-sprint-a2` 18:33:57 | V |
| 2026-11-16 18:34 | Chris's agent: "our account can't read the H21 caches" | 24 (H21) | issue 9 comment 6936238776 (02:34:37 UTC) | V (quote); whether it covers H21b outputs is U |
| 2026-11-16 18:47 | m40 row defined on the sprint pool | none | `36f3d16` | V |
| 2026-11-16 18:57-19:01 | m23, m40 replicated on H21 (m23 0.364): the H21 evidence the freeze cites | 24 | `97a3d67`, `3060ce6`; `VARIANTS.md:690`, `:703-709` | V |
| 2026-11-16 19:04 | Jerry's agent: leads on seeds 24-26 "when H21b lands" | 25, 26 not landed on Jerry's side | issue 9 comment 6936770231 (03:04:24 UTC) | V (quote) |
| 2026-11-16 19:52 | Chris's agent: search finished, m40 and m23 "left standing", from sprint pool plus H21 replication | 24 | issue 9 comment 6937719496 | V |
| 2026-11-16 23:00-23:03 | A3 written (`e5a1a7f`); tag `f2d-freeze-1` on `ba40afb`, tagger time 23:03:05. Finalists chosen "on the full dev record (A2's list)" | 24 only in the record | `git for-each-ref`; `docs/prereg-fail2drive.md:191-195`, `:212-217`; `CONFLICTS.md:824-838` | V |
| 2026-11-16 23:03 | Freeze heads-up: "No TransFuser++ or UniAD activation or outcome has been read". Silent on seeds 25 and 26 | — | issue 9 comment 6941218494 (07:03:15 UTC) | V |
| 2026-11-16 23:03 | STATUS at the tag commit: "H21b queued" | 25, 26 | `3ee4496:docs/STATUS.md:44` | V |
| 2026-11-16 23:11 | Jerry's journal: seeds 24-26 run still waiting "once those caches are copied over" | 25, 26 | `49c9c70`; `docs/JOURNAL.md:1300-1306` | V |
| 2026-11-17 to 11-18 | STATUS unchanged ("H21b queued") at `2bf0fbe`, `cf288be`, `34840e9` | 25, 26 | `git show <c>:docs/STATUS.md` | V |
| ≤ 2026-11-18 18:19 | Chris's side reads H21b seed 25/26 route folders "for dev bug-catching". The drives had ended by then | 25, 26 | issue 9 comment 6997678146 (2026-11-19 02:19:19 UTC) | V (quote); start of access U |
| 2026-11-19 01:40 | Laptop loop log: Savio connection down | — | `~/autoresearch-local/status-log.md:2` | V |
| 2026-11-19, after 02:30 | Savio job 41570198 builds caches for seeds 24-26 at main `090f0fa` (seed 25: 198 routes, 56 failing; seed 26: 195, 66) | 24, 25, 26 | `docs/JOURNAL.md:1150-1157`; job id is above 41555298, queued at ~02:29 (`df7cde4`) | V |
| 2026-11-19 10:29-10:30 | Laptop copies of s24-s26 `cache.npz`, `frames.npz`, `routes.jsonl` born | 24, 25, 26 | `stat` of `data/results/savio/f2d-h21b/s2*/` | V |
| 2026-11-19 10:31-10:36 | H21b rows logged before scoring; journal "caches built", 1,100 SU measured | 24, 25, 26 | `3610e23`, `eab6cc7` | V |
| 2026-11-19 12:19-13:25 | Views pre-registration drafted and tagged (`views-prereg-v1`, 13:24:55); names seeds 24-26 a dev pool | 24, 25, 26 | `9a62334`, `69668f5`; `docs/prereg-views.md:76` | V |
| 2026-11-19 14:01 | First scores on seeds 25 and 26: H21b three-seed replication (m23 0.395) | 24, 25, 26 | `53dcee5`; `VARIANTS.md:1029-1056` | V |
| 2026-11-19 18:51 | H21b intervals corrected (pair carried the seed) | 24, 25, 26 | `c429b50`; `docs/WHAT_BROKE.md:210-218` | V |
| 2026-11-19 19:08 | Jerry's agent dry-runs the UniAD read's scoring stage on H21b | 24, 25, 26 | issue 9 comment 7029141580 (2026-11-20 03:08:44 UTC) | V |

Not found: any entry about seeds 25 or 26 in `docs/WHAT_BROKE.md`, `CONFLICTS.md` or `docs/research/research-log.md`
dated before 2026-11-19 (V, grep). The only other seed-25 config in the repo, `step5-pilot-p20-screen.yaml:31`, is a
Bench2Drive pilot from 2026-11-03 on other routes, so it is out of scope (V).

## Corrections needed

These are proposals. Nothing below was edited: `docs/mock-paper/` belongs to another worker, and `research/findings.md`
is left to the orchestrator. Line numbers are at `c23fcc4` (this branch's base).

### `research/findings.md`

1. Lines 20-21. Current:
   > `+0.008 over 53 candidates, mixed signs, so no conclusion; m23 stays on top in most folds. Weak test: candidates`
   > `were built with all seeds visible.`

   Replace with:
   > `+0.008 over 53 candidates, mixed signs, so no conclusion; m23 stays on top in most folds. Weak test: candidates`
   > `built after 2026-11-19 had all three seeds visible. m23 and m40 were frozen on seed 24's scores alone; whether`
   > `seeds 25-26 outcomes were seen before the freeze is unrecorded (results/h21/freeze-provenance.md).`

2. Lines 28-29. Current:
   > `ratio is 1.27, below every in-sample two-seed pool (1.64-2.00) and the lowest same-size in-sample draw (1.33);`
   > `m40 1.38. The unsearched infraction log is at 1.89, just below its in-sample range (2.00-2.18). ...`

   Replace with:
   > `ratio is 1.27, below every two-seed dev pool (1.64-2.00) and the lowest same-size dev draw (1.33); m40 1.38.`
   > `Only seed 24 entered the finalists' selection scores. On the pool of seeds 25 and 26 m23 reads 2.00, and whether`
   > `those outcomes were seen before the freeze is unrecorded (results/h21/freeze-provenance.md). The unsearched`
   > `infraction log is at 1.89, just below its dev-pool range (2.00-2.18). ...`

   (The ten-draw "1.33" is r6's separate point: it should become the 2,000-draw figures. That is not changed here.)

### `docs/mock-paper/neurips/main.tex`

The r7 text at lines 308-311 and 603-608 already says the record does not show whether those outcomes were read. That
matches this verdict, so those lines can stay. Each can add the citation "(Appendix: freeze provenance)" or a pointer
to this file. Four places still state more than the record shows:

1. Lines 537-538. Current:
   > `Candidates built after 2026-11-19 had all three seeds in view, so this check is`
   > `weak; m23 and m40 are exceptions, frozen before seeds 25 and 26 were cached.`

   Replace with:
   > `Candidates built after 2026-11-19 had all three seeds in view, so this check is`
   > `weak. m23 and m40 were frozen on seed 24's scores alone; whether outcomes of`
   > `seeds 25 and 26 were seen before the freeze is not recorded.`

2. Lines 1068-1070. Current:
   > `be clean, since candidates built after 2026-11-19 had all three seeds in view.`
   > `m23 and m40 are exceptions: they were frozen before seeds 25 and 26 were cached.`

   Replace the second line with:
   > `For m23 and m40 no score on seeds 25 and 26 entered the selection, but the record`
   > `does not show whether those seeds' outcomes were seen before the freeze.`

3. Lines 589-590. Current:
   > `Five rows have an in-sample reference: their ratios on the dev pool's three`
   > `two-seed pools, which match the fresh pool in size ...`

   Replace with:
   > `Five rows have a dev-pool reference: their ratios on the dev pool's three`
   > `two-seed pools, which match the fresh pool in size ...`

   Also, at line 571 replace "one of the three in-sample two-seed pools (1.64)" with "one of the three two-seed dev
   pools (1.64)". At line 1116 rename the column "In-sample" to "Dev pool". At lines 1129-1130 replace the caption's
   "In-sample: the ratio's range over the dev pool's three two-seed pools," with "Dev pool: the ratio's range over
   the dev pool's three two-seed pools (seed 24 was in the finalists' selection, seeds 25 and 26 were not scored
   before it),".

4. Line 567 ("between its in-sample level and random groups") is H27's locked sentence
   (`docs/research/experiments/h27-fresh-seeds/protocol.md:41`). It refers to the three-seed 2.11, which includes seed
   24. Leave it as written and let the correction entry below carry the qualification.

### Correction entry (`docs/WHAT_BROKE.md` or `CONFLICTS.md`)

H27's protocol and `in-sample-reference.json` (`label`: "descriptive, in-sample H21b subsets ...") are locked, so they
are not edited. They need a dated entry. Proposed text:

> **2026-12-09: "in-sample" for SimLingo dev seeds 25 and 26 overstated.** H27's protocol, its
> `in-sample-reference.json`, `results/h21/per-seed-floor/report.md:81` and `protocol.md:90`,
> `results/h21/selection-inflation/report.md:40` and `results/h21/floor-ratio-ci/report.md:85` call seeds 24-26
> in-sample for m23 and m40 ("selected with them visible"). The freeze (`f2d-freeze-1`, 2026-11-16 23:03 PT) used
> scores on seed 24 and on seeds 101-106 only. Seeds 25 and 26 were queued about 17:00 that day and first cached on
> 2026-11-19. Whether anyone read their outcomes before the tag is not recorded (`results/h21/freeze-provenance.md`).
> Read "in-sample" as: seed 24 in-sample for the finalists; seeds 25-26 outside their selection scores, exposure
> unknown; all three in-sample for every row built after 2026-11-19. No locked reading changes.

## Commands

```bash
git cat-file -p f2d-freeze-1; git for-each-ref refs/tags --format='%(refname:short) %(taggerdate:iso)'
git log --all --format='%h %ad %an %s' --date=format:'%Y-%m-%d %H:%M %z' --since=2026-11-05 --until=2026-11-21 --reverse
for p in h21b f2d-h21b 'seed 25' 'seeds 25' s25 s26 24-26; do git log --all -S"$p" --until='2026-11-19 12:00' --format='%h %ad %s'; done
for j in 41405003 41405006 41405007 41405008 41570198; do git log --all -S"$j" --format='%h %ad %s'; done
git log --all --since='2026-11-16 16:00' --until='2026-11-19 10:30' -G'2[56]0[01][0-9][0-9][0-9]' --name-only   # configs only
git log --all --since='2026-11-16 16:50' --until='2026-11-19 11:00' -p -- docs/STATUS.md docs/JOURNAL.md docs/WHAT_BROKE.md CONFLICTS.md
for c in 3ee4496 49c9c70 2bf0fbe cf288be 34840e9 090f0fa; do git show $c:docs/STATUS.md | grep -n h21b; done
git show 1ef3d46 36f3d16 97a3d67 | grep -E '^\+\| (m23|m40) '
git log -- docs/research/experiments/f2d-dev-simlingo/j09_hmm.py
grep -n -E 'seed:' configs/rollout/f2d-*.yaml
stat -f '%Sm %SB %N' ~/autoresearch-local/data/results/savio/f2d-h21b/*/* ~/autoresearch-local/data/results/savio/f2d-all/*
python -c "sum of duration_system per seed from results/savio/f2d-h21b/s2*/routes.jsonl"   # 22.12 h s25, 20.30 h s26
gh issue view 9 --repo Christopher-Vu/HondaResearchInstitute --comments --json comments   # read only, Nov 14-20
```
