# Citation audit round 15: NeurIPS mock paper, 2026-12-11

Scope: r14's open items (`cite-audit-neurips-20261211-r14.md:168-177`), the changes to `docs/mock-paper/neurips/` since
r14, the two known `docs/paper/refs.bib` defects, and the fixes these call for. Line numbers refer to `main.tex` at
1c4e804 (this round's last commit).

## Summary

- **Bench2Drive's released evaluation tool does not keep the minimum-speed factor.** Its scorer marks the event
  `'unused'` and skips it, and its README says the penalty was removed on 2024-08-19. Both lanes' scorers keep the
  CARLA Leaderboard 2.0 factor instead. So H4's "driving score" is not the score that the cited work defines. The
  comparison between arms is still like for like, because both arms use the same scorer.
- **One reworded sentence put a bug on the cited work, and it is fixed.** Review r19 changed L874 to "its
  Bench2Drive runner gave driving scores above 100". Bench2Drive's own scorer cannot exceed 100. The bug came from
  Bench2Drive's scenario runner running under Fail2Drive's leaderboard (Task 1). The sentence and the Table 7 caption
  now name both parts, and H4 now says which score it uses.
- **The four closed-access sources are still unread.** These are Holm 1979, Efron 1987, Davison and Hinkley 1997, and
  Cochran 1977. No legitimate open copy was reachable from this laptop (Task 1). The paper's use of Holm agrees with
  the standard step-down procedure, which a secondary source gives. The paper's "basic" interval is the reflected
  percentile interval that R's `boot` and SciPy call "basic". Both verdicts are unchanged.
- **Review r19 added or reworded no `\citep`/`\citet`.** Of its edits in four commits, one sentence next to a
  citation was wrong (above), and one comment was stale (the preamble's bib counts). Both are fixed.
- **Both `docs/paper/refs.bib` defects are confirmed against Crossref today.** The corrected entries are in Task 3.
  `docs/paper/` was not edited.
- Build: 22 pages, 0 undefined references, 0 BibTeX warnings, 0 `[?]`, 0 overfull boxes. **The body now fills page
  9 to its last line, and References start at the top of page 10** (before this round: line 51 of 56 on page 9). No
  body text moved past page 9.

**Counts.** Citation uses in `main.tex`: 46, with 38 keys and all 38 cited. Checked this round: 7 uses of the 4 keys
that r14 left open (Holm ×2, Efron 1987 ×2, Davison and Hinkley ×2, Bench2Drive ×1), plus 9 r19 edits. Wrong: 1
(Bench2Drive, L870-879: the score is mislabelled and the bug is put on Bench2Drive). Fixed: 1. Stale comments
fixed: 2 (preamble L16-18 and the L209 absence-claim comment). Still partly supported or secondary: 6 (Holm ×2,
Efron 1987 ×2, Davison ×2). The verdicts did not change, and none of the 6 is wrong.

## Task 1: r14's open items

| Item | What was tried (2026-12-11, one request each, generic User-Agent) | Source text | Result |
|---|---|---|---|
| **Bench2Drive's tool and the minimum-speed factor** | GitHub API: default branch `0.0.4` = commit 55831bf (2026-11-16); `leaderboard/leaderboard/utils/statistics_manager.py`, its history, `tools/merge_route_json.py`, `README.md`; SimLingo's vendored copy (RenzKa/simlingo 743b243) | `statistics_manager.py:36-37`: `# TrafficEventType.MIN_SPEED_INFRACTION: [0.7, 'decreases'],` / `TrafficEventType.MIN_SPEED_INFRACTION: [0.7, 'unused'],`; `:359-360`: `elif penalty_type == "unused": pass`. Commit 087f74f (2024-08-19, "update metric and polish codebase") made the change. README: "[2024/08/19] ... we remove the penalty for minimum speed in calculating the Drive Score" and, under V0.0.2, "Drive Score removes min speed penalty". `merge_route_json.py` averages `score_composed` over 220 routes. SimLingo's `Bench2Drive/.../statistics_manager.py` is the same blob (c0ce5fb) | **Closed: the tool drops the factor.** This agrees with the paper's Sec. 3.3 (r14) |
| What the mock paper's runs used | `closed-loop-s4/collect.sbatch:63-72, :76` (Lane T: `LB=$F2D/leaderboard`, scenario runner from `.runtime/simlingo/Bench2Drive/scenario_runner`); `plant_f2d.sbatch:90`, `collect.sbatch:121` (`leaderboard_evaluator_local`); fetched `statistics_manager_local.py` at fail2drive bceb18a (the pinned `FAIL2DRIVE_REVISION`) and plant2 6269e5a; Leaderboard 2.0 (`carla-simulator/leaderboard`, branch `leaderboard-2.0`); both `MinimumSpeedRouteTest` versions | Fail2Drive `:38` and PlanT 2.0 `:37`: `MIN_SPEED_INFRACTION: [0.7, 'decreases']`, the same as Leaderboard 2.0 `:36`. The formula `1 - (1 - penalty_value) * (1 - event_value / 100)` is the same in all three. Leaderboard 2.0's scenario runner adds the event only `if checkpoint_value < self.success_value`. Bench2Drive's (SimLingo copy) sets `self.test_status = "FAILURE"` and appends the event at every checkpoint | H4's `score_composed_lb2` (`score.py:86-87`) keeps the penalty below traffic speed in both lanes. Lane T's scores went above 100 because Bench2Drive's runner logs every checkpoint while Fail2Drive's scorer applies the factor. This is not a fault in Bench2Drive's tool |
| **Holm 1979 step levels** | OpenAlex W2121044470; Semantic Scholar (rate-limited); archive.org (no 1979 scan of the journal); JSTOR 4615733 (renders nothing without a browser); zbmath.org (403); api.zbmath.org (TLS chain not verifiable; not bypassed) | **Not reached.** The only listed copy is `www.ime.usp.br/~abe/lista/...pdf`, a JSTOR scan on a course page. It was not used, as in r10. Secondary: the Wikipedia article "Holm-Bonferroni method", section Formulation: "Is P_1 ≤ α/m? If so, reject H_1 and continue to the next step, otherwise EXIT." / "Is P_2 ≤ α/(m-1)? ..." / "for each P value, test whether P_k ≤ α/(m+1-k)". Naming section, quoting the paper: "we will call our test the sequentially rejective Bonferroni test". Its citation gives vol. 6, issue 2, pp. 65-70, MR 538597, JSTOR 4615733 | **Open; application consistent with the secondary text.** The paper has m = 2 and α = 0.05. The smaller p (Lane T, 0.027) is tested first at 0.025 and misses it, so the procedure stops (L827-829, L1452-1459). Lane P's p (0.428) fails at both possible levels, 0.025 and 0.05 (L1453). "Each H2 is tested at its H1's level" (L793) is the plan's gatekeeping rule (`prereg-closed-loop.md:178`), not Holm's, and the sentence does not attribute it to Holm. Issue 2 still rests on secondary records |
| **Davison and Hinkley's "basic" interval** | OpenAlex W4298872162 and Semantic Scholar (both closed); archive.org (no copy); Cambridge Core book page (chapters only; the Contents pages need "Get access"); the authors' page statwww.epfl.ch/davison/BMA (TLS verification failed; not bypassed); Davison, Hinkley and Young 2003 (co-author's page; no definition of the basic interval) | **Not reached.** Secondary: `boot` 1.3-32 `man/boot.ci.Rd`: "the basic bootstrap interval"; "The formulae on which the calculations are based can be found in Chapter 5 of Davison and Hinkley (1997)". DESCRIPTION: "Functions and datasets for bootstrapping from the book". Cambridge Core: ch. 5 "Confidence Intervals", pp. 191-255 | **Open; the name matches what was computed.** The paper's "basic intervals" (L670) and "basic bootstrap" (L1246) are `[2t - q(0.975), 2t - q(0.025)]` (`results/h21/bca-floor/run.py:165-167`). `tests/test_bca_floor.py:29` asserts that this equals SciPy's `method="basic"`. So the paper's name is the standard name for the interval it computed. The citation stays secondary |
| **Efron 1987 JASA (BCa)** | OpenAlex W2126728600 and Semantic Scholar (`openAccessPdf.status` CLOSED); tandfonline (403); DiCiccio and Efron 1996, Statist. Sci. 11:189-228 (OpenAlex lists it as open, but projecteuclid.org returned an Incapsula bot check) | **Not reached.** Secondary: `boot.ci.Rd` cites "Efron, B. (1987) Better bootstrap confidence intervals (with Discussion). JASA, 82, 171-200" for its `bca` type. The JASA record gives 171-185 for the article. 171-200 includes the discussion | **Open; unchanged** (supported by the round 8-10 record). The code's BCa (`run.py:144-162`) cites Efron and Tibshirani 1993 §14.3 for its formula, and the paper cites Efron 1987 as the method's origin. These agree |
| **Cochran 1977** | archive.org: 6 copies, all `access-restricted-item: true`; search-inside for "finite population correction" on `samplingtechniqu0000coch` returned 403 ("Item not available") | **Not reached** | **Open.** The finite-population factor (L1227) stays uncited |

## Task 2: changes since r14

r14 audited `main.tex` at 1e4fede. The review-r19 commits e6e177b, 4f5f2f2, b0adb4d and de43a1e were made in
parallel and merged together with r14 (e24fb87). Nothing changed under `docs/mock-paper/neurips/` after e24fb87, so
the range checked is `git diff 1e4fede e24fb87`.

| Line (now) | r19 change | Check | Verdict |
|---|---|---|---|
| — | `\citep`/`\citet` added or reworded | `git diff 1e4fede e24fb87 -- main.tex \| grep cite` gives no citation command on any added line | **none** |
| 879 (was 874) | "its scenario runner" → "its Bench2Drive runner gave driving scores above 100" (b0adb4d, concern 114) | Task 1: Bench2Drive's scorer gives the event no factor. The >100 scores came from Bench2Drive's scenario runner under Fail2Drive's leaderboard (`collect.sbatch:63-72`) | **wrong (misattribution), fixed** |
| 15-18 | preamble: "per its header (cite audit r13), 23 of its 38 entries match ..., 8 were corrected" (e6e177b) | r14 completed `jia2024bench2drive` (34a70b9). A field-by-field diff today gives 22 identical, 9 differing, 7 only here | **stale comment, fixed** |
| 329-330 | count "at least 287 by 2026-12-11" and its tag (e6e177b) | the tag cites `VARIANTS.md:2531`, `:2596`, as r14 proposed | matches r14 fix 1; no citation |
| 375, 497 | comment pointers `prereg-views.md:129`; "agree within rounding" (e6e177b) | r13 open items 2 and 3 | closed by r19 |
| 648-650, 1303-1331 | seed-copy caveat and Appendix E paragraph (4f5f2f2) | uncited internal claims. No citation use in them | outside citation scope; not re-measured |
| 729-730, 1627-1632 | `closed-loop-prereg-v1` tag provenance (b0adb4d) | no citation | outside scope |
| 1432 | the 60th route "fails setup in both lanes" (de43a1e) | `WHAT_BROKE.md:45-46` (InterurbanActorFlow, "a real setup failure in both lanes") | matches |

The other r14 proposals: fix 1 was applied by r19, and fix 4 (the L209 comment) is applied here. Fix 3 is applied
here, because Task 1 closed the question that made it the owner's choice. Fix 2 (Timeline L1613 and L1617 still say
"scored once" without the Fail2Drive scope) and fix 5 (a nit) are not citation uses and are left for review r20.

## Task 3: `docs/paper/refs.bib` defects (for Chris; not edited)

Crossref was fetched today. `api.crossref.org/works/10.52202/079017-0025` gives "Bench2Drive: Towards Multi-Ability
Benchmarking of Closed-Loop End-To-End Autonomous Driving", Jia, Yang, Li, Zhang, Yan, in "Advances in Neural
Information Processing Systems 37", pages 819-844, 2024. `api.crossref.org/works/10.52202/085713-1337` gives "SAFE:
Multitask Failure Detection for Vision-Language-Action Models", Gu, Ju, Sun, Gilitschenski, Nishimura, Itkina,
Shkurti, in "Advances in Neural Information Processing Systems 38", pages 44801-44836, 2025. Neither record has a
`volume` field. The volume comes from the container title, as r14 recorded with the proceedings page's
`citation_volume` 37.

`docs/paper/refs.bib:57` (Bench2Drive) lacks volume, pages and DOI. Corrected entry:

```bibtex
@inproceedings{jia2024bench2drive,
  title     = {{Bench2Drive}: Towards Multi-Ability Benchmarking of Closed-Loop End-To-End Autonomous Driving},
  author    = {Jia, Xiaosong and Yang, Zhenjie and Li, Qifeng and Zhang, Zhiyuan and Yan, Junchi},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS) Datasets and Benchmarks Track},
  volume    = {37},
  pages     = {819--844},
  year      = {2024},
  doi       = {10.52202/079017-0025},
  eprint    = {2406.03877},
  archivePrefix = {arXiv},
  note      = {CARLA 0.9.15; state the benchmark version (v0.0.3 vs v0.0.4) when reporting numbers}
}
```

`docs/paper/refs.bib:296` (SAFE) has `pages = {40041--40076}`, which matches no primary record (r12). It also has no
DOI. Corrected entry:

```bibtex
@inproceedings{safe2025,
  title     = {{SAFE}: Multitask Failure Detection for Vision-Language-Action Models},
  author    = {Gu, Qiao and Ju, Yuanliang and Sun, Shengxiang and Gilitschenski, Igor and Nishimura, Haruki and Itkina, Masha and Shkurti, Florian},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  volume    = {38},
  pages     = {44801--44836},
  year      = {2025},
  doi       = {10.52202/085713-1337},
  eprint    = {2506.09937},
  archivePrefix = {arXiv}
}
```

Both entries equal the mock paper's own entries, field for field. `docs/paper/*.tex` contains no "driving score" or
minimum-speed wording, so the H4 definitional point does not apply there.

## Task 4: edits and build

| Commit | File | Change |
|---|---|---|
| 36382fd | `main.tex` L870-873 | adds "Our runners keep CARLA Leaderboard~2.0's minimum-speed penalty, which Bench2Drive's own score drops." with a source tag (Bench2Drive 0.0.4 `statistics_manager.py:37`, `:359-360`; 087f74f; README; Fail2Drive, PlanT 2.0 and Leaderboard 2.0 scorer lines; `score.py:86-87`) |
| 36382fd | `main.tex` L879 | "its Bench2Drive runner gave" → "its runner, Bench2Drive's scenario runner under Fail2Drive's leaderboard, gave", tagged (`collect.sbatch:63-72`, `:76`; both `MinimumSpeedRouteTest` versions; Fail2Drive `statistics_manager_local.py:38`, `:342-343`) |
| 36382fd | `main.tex` Table 7 caption L1434-1436 (tag L1433) | "the leaderboard's factor for that event" → "The factor that Fail2Drive's leaderboard gives that event (Bench2Drive's own scorer gives none)", tagged |
| 36382fd | `main.tex` L209 (comment) | r14's full read of Babu, Panda and Tas recorded beside "a scan, not a full read" (r14 fix 4) |
| fcce11c | `refs.bib` | r15 retry records on `holm1979simple`, `efron1987better`, `davison1997bootstrap` (what was tried; secondary text; the code's basic interval) |
| 1c4e804 | `main.tex` L16-18 (comment) | preamble bib counts 23/8/7 → 22/9/7, per r14's header and today's diff |
| fe51e19 | `mock-paper-neurips.pdf` | rebuilt from 36382fd + fcce11c. 1c4e804 changes a comment only |

Build (`tectonic -X compile main.tex`): 22 pages (unchanged), 0 undefined references, `main.blg` with 0 warnings, 0
`[?]` in the text, 0 overfull boxes. The 3 underfull boxes (log lines 510, 532 and 538) are not from this round's
lines. The two added lines moved References from line 51 of page 9 to the top of page 10. The body (Limitations) now
ends on the last line of page 9, so any further addition to Sections 1-6 needs a cut. Check script output:
`check_sealed_imports.py` reports "ok: 26 file(s) clean", and `check_configs.py` exits 0. No Python file was touched,
so pytest was not run.

## Still open

- Holm step levels from the primary text, and Holm issue 2; Davison and Hinkley's own definition of "basic"; Efron
  1987's JASA text; Cochran 1977. None is reachable here through a legitimate host. Two leads need a browser or a
  person: DiCiccio and Efron 1996 (open on Project Euclid behind a bot check) and the Davison and Hinkley book page
  at statwww.epfl.ch (TLS fails from this sandbox).
- `docs/paper/refs.bib:57` and `:296`, with exact entries above, for Chris.
- For review r20: Timeline L1613 and L1617 say "scored once" without the Fail2Drive scope (r14 fix 2); the optional
  L665 nit (r14 fix 5); the page-9 budget is now full.
- Carried: `freeze-rule/report.md:20` wording; replay route-list provenance (needs Savio); r13 item 4 (Gupta's closed
  loop in Section 2, owner's decision).

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH; D=$TMPDIR/r15dl; UA='cite-check/1.0 (generic)'
git log --oneline e24fb87..HEAD -- docs/mock-paper/neurips/; git merge-base --is-ancestor 1e4fede e6e177b
git diff 1e4fede HEAD -- docs/mock-paper/neurips/main.tex
grep -n 'cite[pt]\?{' docs/mock-paper/neurips/main.tex | grep -v '^[0-9]*:%'
# fetches, one each, curl -A "$UA", into $D:
#   https://api.crossref.org/works/{10.52202/079017-0025,10.52202/085713-1337}
#   https://api.github.com/repos/Thinklab-SJTU/Bench2Drive{,/git/trees/0.0.4?recursive=1,/commits/0.0.4,
#     /commits?path=leaderboard/leaderboard/utils/statistics_manager.py&sha=0.0.4,/commits/087f74f521}
#   https://raw.githubusercontent.com/Thinklab-SJTU/Bench2Drive/55831bf.../{leaderboard/leaderboard/utils/statistics_manager.py,
#     tools/merge_route_json.py,leaderboard/leaderboard/scenarios/route_scenario.py,README.md}
#   https://api.github.com/repos/RenzKa/simlingo{,/commits/main,/git/trees/main?recursive=1}
#   https://raw.githubusercontent.com/RenzKa/simlingo/743b243.../{Bench2Drive/leaderboard/leaderboard/utils/statistics_manager.py,
#     leaderboard/leaderboard/utils/statistics_manager.py,Bench2Drive/scenario_runner/srunner/scenariomanager/scenarioatomics/atomic_criteria.py}
#   https://raw.githubusercontent.com/carla-simulator/{leaderboard/leaderboard-2.0/leaderboard/utils/statistics_manager.py,
#     scenario_runner/leaderboard-2.0/srunner/scenariomanager/scenarioatomics/atomic_criteria.py}
#   https://raw.githubusercontent.com/autonomousvision/fail2drive/bceb18a.../leaderboard/leaderboard/{utils/statistics_manager.py,
#     utils/statistics_manager_local.py,leaderboard_evaluator_local.py}
#   https://api.github.com/repos/autonomousvision/plant2{,/git/trees/HEAD?recursive=1}
#   https://raw.githubusercontent.com/autonomousvision/plant2/6269e5a.../leaderboard_autopilot/leaderboard/{leaderboard_evaluator_local.py,
#     utils/statistics_manager_local.py}
#   https://api.semanticscholar.org/graph/v1/paper/batch (3 DOIs); .../paper/search?query=A+Simple+Sequentially... (429)
#   https://archive.org/advancedsearch.php (Davison-Hinkley, Efron-Tibshirani, sequentially rejective, SJS 1979, Cochran)
#   https://archive.org/metadata/samplingtechniqu0000coch; https://ia601403.us.archive.org/fulltext/inside.php?...q="finite population correction" (403)
#   https://www.googleapis.com/books/v1/volumes?q=... (quota 0); https://api.zbmath.org/v1/document/_search?... (TLS fail)
#   https://statwww.epfl.ch/davison/BMA/ (TLS fail); https://www.ma.ic.ac.uk/~ayoung/papers/1063994969.pdf
#   https://api.openalex.org/works?filter=openalex:W2121044470|W4298872162|W2126728600; .../works/doi:10.1214/ss/1032280214
#   https://projecteuclid.org/.../10.1214/ss/1032280214.pdf (Incapsula bot check)
#   https://en.wikipedia.org/w/api.php?action=parse&page=Holm–Bonferroni_method&prop=wikitext
#   https://catdir.loc.gov/catdir/toc/cam027/96030064.html
#   https://raw.githubusercontent.com/cran/boot/master/{man/boot.ci.Rd,DESCRIPTION}
# WebSearch x3 (Efron 1987 tech report; Holm 1979 pdf; Davison-Hinkley basic); WebFetch: zbmath.org (403), tandfonline (403),
#   jstor.org/stable/4615733 (no content), cambridge.org/core book page (x2), statwww.epfl.ch (TLS)
git hash-object $D/sl-b2d-sm.py $D/leaderboard_leaderboard_utils_statistics_manager.py $D/sl-root-sm.py
grep -n 'MIN_SPEED_INFRACTION: \[' $D/*.py; sed -n 2055,2085p $D/sl-b2d-ac.py; sed -n 2055,2080p $D/lb2-sr-ac.py
sed -n 55,78p docs/research/experiments/closed-loop-s4/collect.sbatch; sed -n 100,150p adapters/simlingo/sweep_local.py
sed -n 75,95p docs/research/experiments/closed-loop-s6/score.py; sed -n 120,172p results/h21/bca-floor/run.py
grep -n -i holm docs/prereg-closed-loop.md; cat results/closed-loop/holm.json
python -I $TMPDIR/r15s/bibdiff.py docs/mock-paper/neurips/refs.bib docs/paper/refs.bib   # 38; 22 identical; 9 differ; 7 only here
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np-r15 --keep-logs   # also --outdir $TMPDIR/np-base before edits
grep -c -i undefined $TMPDIR/np-r15/main.log; grep -c -i warning $TMPDIR/np-r15/main.blg; grep -c -i overfull $TMPDIR/np-r15/main.log
pdfinfo $TMPDIR/np-r15/main.pdf; pdftotext -layout $TMPDIR/np-r15/main.pdf main.txt; grep -c '\[?\]' main.txt
cp $TMPDIR/np-r15/main.pdf docs/mock-paper/neurips/mock-paper-neurips.pdf
PYTHONPATH=src python scripts/check_sealed_imports.py; PYTHONPATH=src python scripts/check_configs.py
```
