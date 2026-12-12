# Citation audit round 16: NeurIPS mock paper, 2026-12-12

Scope: r15's open items (`cite-audit-neurips-20261211-r15.md`, "Still open"), the changes to `docs/mock-paper/neurips/`
since r15's last commit (1c4e804), the sources of three new method families, the two known `docs/paper/refs.bib`
defects, and the fixes these call for. A first worker (branch `lw/20261212-093505-13148`) hit the usage limit after two
commits; this report covers its fixes and the rest. Line numbers refer to `main.tex` at 8f4d71d.

## Summary

- **Two uncited sentences put Fail2Drive's scenarios on CARLA, and both are fixed.** Review r20 wrote "the 25 CARLA
  scenario classes that hold the pairs" (now L1608, L1627). Only 8 of the 25 are defined in CARLA's Leaderboard 2.0
  scenario runner. The other 17 exist only in Fail2Drive's code, and none of them is in Bench2Drive's either.
- **The first fix needed a second step.** The saved fix said "17 added by Fail2Drive". But Fail2Drive's paper uses the
  same words for something else: its "17 new scenario classes" are the 17 types that the mock paper scores. The 17 code
  classes do not match those types one to one. For example, Wall and FullyBlocked both use the `RoadBlocked` class.
  The text now names the key as "scenario-runner classes" and says that they do not match the 17 types.
- **Holm, Efron 1987 and Davison and Hinkley now have peer-reviewed secondary sources, but the primaries are still
  unread.** For Holm, Giacalone et al. 2018 (BMC, read in full on PubMed Central) gives the step-down levels and the
  issue number. For Efron 1987 and Davison and Hinkley, Hesterberg 2015 gives the attribution. Its text was read from
  the arXiv preprint, which is the only open version. No verdict changed.
- **No `\citep`/`\citet` was added after r15. Five were moved or had their sentence reworded, and all five still hold.**
  The aIB, SNF and regularised CCA families are not named in the mock paper, so they have no citation use. Their sources
  were still checked, because the reports that use them mark the citations as unverified.
- **Both `docs/paper/refs.bib` defects are still there and are confirmed against Crossref today.** Task 3 gives the
  exact entries for Chris. `docs/paper/` was not edited.
- Build: 23 pages (the same as origin/main), 0 undefined references, 0 BibTeX warnings, 0 `[?]`, 0 overfull boxes, and
  5 underfull boxes (the same as origin/main). The body ends on page 9, and References start on page 9 at line 39 of 49.
  Only pages 18 and 19 changed.

**Counts.** `main.tex` has 46 citation uses of 38 keys, and every bib entry is cited. This round checked 9 citation
uses: Holm ×2, Efron 1987 ×2 and Davison and Hinkley ×2 (r15's open items), and efron1993introduction ×1,
gerstenecker2025plant2 ×1 and gerstenecker2026fail2drive ×1 (moved or reworded since r15). It also checked 4 uncited
attributions: the glossary's Fail2Drive pair, the two "CARLA scenario classes" mentions, and the newly named Dice
metric. Wrong: 2 (the two CARLA mentions). Fixed: 2, plus 1 follow-up fix for clarity. Wrong `\cite` uses: 0. Six uses
are still supported only by secondary sources (Holm ×2, Efron 1987 ×2, Davison ×2). None of the six is wrong.

## Task 1: r15's open items

| Item | What was tried (2026-12-12, one request each, generic User-Agent) | Source text | Result |
|---|---|---|---|
| **Holm 1979 step levels and issue 2** | OpenAlex (still closed); PubMed Central eutils for Giacalone, Zirilli, Cozzucoli and Alibrandi, *BMC Med. Res. Methodol.* 18:81, 2018, PMC6054729, doi 10.1186/s12874-018-0540-8 (CC BY) | "if the first p-value is greater than or equal to α/K, the procedure is stopped and no p-values are significant. Otherwise ... the second p-value is compared to α/(K-1)"; reference 26: "Holm S A simple sequentially rejective multiple test procedure Scand J Stat 1979 6 2 65 70" | **Supported by a peer-reviewed secondary source, and issue 2 is confirmed by its reference list.** The paper's use (m = 2, α = 0.05; Lane T's p = 0.027 is above 0.025, so the procedure stops) fits the procedure. The primary text is still unread. Recorded in `refs.bib` by abc2404 |
| **Efron 1987 (BCa)** | OpenAlex (closed); Crossref 10.1080/00031305.2015.1089789 (Hesterberg, *The American Statistician* 69(4):371-386, 2015); arXiv 1411.5279 | Hesterberg: "The bootstrap BCa confidence interval (Efron, 1987) makes use of another kind of bias estimate, the fraction of the bootstrap distribution that is ≤ θ̂" | **Attribution supported by a peer-reviewed secondary source.** The arXiv API lists only v1 (2014-11-19), so the quoted wording is the preprint's. The published TAS text was not read. Caveat added to `refs.bib` (bde5cf9) |
| **Davison and Hinkley's "basic" interval** | as above; Infoscience EPFL record 20.500.14299/229819 (metadata only; it links to statwww.epfl.ch/davison/BMA) | Hesterberg Sec. 5.4: "the reverse bootstrap percentile interval, called 'basic bootstrap confidence limits' in (Davison and Hinkley, 1997)"; "The reverse percentile interval is (2θ̂ − q_{1−α/2}, 2θ̂ − q_{α/2})" | **The name and the formula match the interval that was computed** (`results/h21/bca-floor/run.py:165-167`). The book's own text is still unread |
| DiCiccio and Efron 1996 (lead from r15) | projecteuclid.org, `.../10.1214/ss/1032280214.full` | Incapsula bot check (HTTP 200, no content) | **Not reached.** Needs a browser |
| statwww.epfl.ch/davison/BMA (lead from r15) | curl | exit 60: TLS certificate verification failed. Not bypassed | **Not reached** |
| **Cochran 1977** | OpenAlex search ("Sampling Techniques Cochran", 1977): the book is not listed as open | — | **Open.** No change is needed: the finite-population factor (L1264, 1.74 = 1/√0.33, with 0.33 = 1 − 67/100) stays uncited on purpose, like Spearman (r11) |

r15's other open items are not citation uses. r20 applied the Timeline fix (r14 fix 2) in 83cafbb. r14 fix 5 ("two
sensitivity variants include 0") is still in the text at L1245, and Task 4 lists it for review r21.

## Task 2: changes since r15

`git diff 1c4e804 origin/main -- docs/mock-paper/neurips/main.tex` (commits 91f724c to 81b6ec2: H27 third-seed read,
d567ae8 whole-paper pass, and r20's reapply e99b3ae and 83cafbb). No citation command was added. Here is each change
that touched a citation or an attribution:

| Line (now) | Change | Check | Verdict |
|---|---|---|---|
| 236-238 | "generalisation route (our slice)" added to the sentence that cites `gerstenecker2026fail2drive` | Fail2Drive (arXiv 2604.08535): "pairing each generalization route with an in-distribution counterpart at the same location and with identical traffic configuration, we isolate the effect of a targeted structural change" | **supported** |
| 226-228 | new glossary: "A Fail2Drive pair holds a slice route, which carries one unseen scenario, and its twin, the base route on the same road" (uncited; the cite follows at L238) | the same passage; abstract: "a paired-route benchmark for closed-loop generalization on truly unseen long-tail ..." | **supported** |
| 704 | the `gerstenecker2025plant2` cite moved to "Lane P retrains PlanT~2.0"; "drives from a list of the objects around the car" kept at L718 with its tag (L716) | tag: arXiv 2511.07292 abstract, "object-centric planning transformer" (r3). Fail2Drive also calls PlanT 2.0's input "a sparse object representation" | **supported** |
| 1247, 1250 | the percentile (`efron1993introduction`), BCa (`efron1987better`) and basic (`davison1997bootstrap`) cites moved from Section 4.2 into Appendix E, "Reading against the dev pool"; "(Appendix E)" became "(details below)" | the cited sentence is unchanged. "details below" points to "Intervals inside the dev pools" (L1271), which is below it in the same appendix | **supported** (Task 1 for the two closed sources) |
| 1608-1611, 1627 | "the 25 CARLA scenario classes that hold the pairs" (r20, uncited) | the 25 classes are the `scenario` field of the slice routes (`results/h21/resample-key/protocol.md:43-48`; `resample-key.json` `scenario_of_pair`). Fetched trees: CARLA `scenario_runner` branch leaderboard-2.0 at d7bcaf0 (34 files) and Fail2Drive at bceb18a (39 files). All cached blobs match their tree SHAs. 8 classes are defined in both (ConstructionObstacle, ConstructionObstacleTwoWays, DynamicObjectCrossing, ParkingCrossingPedestrian, ParkingExit, PedestrianCrossing, VehicleOpensDoorTwoWays, VehicleTurningRoutePedestrian). 17 are defined only in Fail2Drive (e.g. PedestriansOnRoad in `pedestrian_on_road.py`; RoadBlocked in `roadblocked.py`). Bench2Drive 0.0.4 (55831bf) defines none of the 17. Its four shared files define only Accident, AccidentTwoWays, ConstructionObstacle, ConstructionObstacleTwoWays, HardBreakRoute, HazardAtSideLane, HazardAtSideLaneTwoWays, OppositeVehicleJunction, OppositeVehicleRunningRedLight, OppositeVehicleTakingPriority, ParkedObstacle and ParkedObstacleTwoWays | **wrong (misattribution), fixed** in c1246a9 |
| 1608-1611 | the saved fix's "(8 from CARLA's Leaderboard~2.0, 17 added by Fail2Drive)" | Fail2Drive's abstract says "17 new scenario classes", and Sec. 3 says "We introduce 17 novel scenario classes". These are the paper's 17 types (L240, "17 scenario types"), not the code classes. From the manifest's slice routes: Wall and FullyBlocked share RoadBlocked; CustomObstacles and PassableObstacles share CustomObstacle and CustomObstacleTwoWays; Animals spans 4 CARLA classes; PedestrianCrowd spans 5 classes | **ambiguous, fixed** in 43b38be: "the 25 scenario-runner classes of the pairs' slice routes (8 from CARLA's Leaderboard~2.0, 17 from Fail2Drive, which do not match its 17 types one to one)" |
| 1633 | r20 named "Jaccard or Dice" (uncited) | Dice is a standard named statistic used as one choice in a grid, and the paper makes no claim about its source. This follows the r11 policy for Spearman and PCA. Ready entry if wanted: Crossref 10.2307/1932409, Lee R. Dice, "Measures of the Amount of Ecologic Association Between Species", *Ecology* 26(3):297-302, 1945 | **left uncited on purpose** |

**New method families (aIB, SNF, regularised CCA).** `main.tex` does not name any of them, so they have 0 citation uses.
The paper refers to them only through the try count (L344). Their reports mark their citations as unverified, so the
sources were checked here. These results are for whoever adds the families to a paper later. The reports themselves
were not edited:

- **aIB.** Slonim and Tishby, "Agglomerative Information Bottleneck", *Advances in Neural Information Processing
  Systems* 12, 1999 (proceedings.neurips.cc metadata: `citation_volume` 12, `citation_publication_date` 1999; the PDF's
  page header reads 621). The paper says: "in each step we perform 'the best possible merge', i.e. merge the
  components ... which minimize δI_Y", and "δI_Y(z_i, z_j) = (p(z_i) + p(z_j)) · JS_Π2(p(y|z_i), p(y|z_j))", with the
  merge prior "π_i = p(z_i)/p(z_k)". This matches the description in `results/h21/j123/report.md:18-21` and
  `src/discovery/j123_aib.py:14-18`: the loss is the total mass times the mass-weighted Jensen-Shannon divergence.
- **SNF.** Crossref 10.1038/nmeth.2810: Wang, Mezlini, Demir, Fiume, Tu, Brudno, Haibe-Kains and Goldenberg, "Similarity
  network fusion for aggregating data types on a genomic scale", *Nature Methods* 11(3):333-337, 2014. The PubMed
  abstract says: "constructing networks of samples ... for each available data type and then efficiently fusing these
  into one network". The authors' R package SNFtool 2.3.1 (`SNF.R`) builds each view's K-nearest-neighbour kernel and
  updates it as `newW[[j]] %*% (sumWJ/(LW-1)) %*% t(newW[[j]])`. That update is the "smoothed through the others" step
  in `results/h21/j113/report.md:14-16`. The paper's methods text is closed and was not read. SNFtool's `\references`
  gives an older title. Use Crossref's.
- **CCA and its ridge form.** j118 cites Hotelling 1936 for CCA. Crossref 10.1093/biomet/28.3-4.321: "Relations Between
  Two Sets of Variates", *Biometrika* 28(3-4):321-377, 1936. The usual source for ridge-regularised CCA is Vinod 1976.
  Crossref 10.1016/0304-4076(76)90010-5: "Canonical ridge and econometrics of joint production", *Journal of
  Econometrics* 4(2):147-166, 1976. Only the metadata was checked for both. Their texts were not read.

## Task 3: `docs/paper/refs.bib` defects (for Chris; not edited)

Both are still present at origin/main. Crossref was fetched again today.
`api.crossref.org/works/10.52202/079017-0025`: "Bench2Drive: Towards Multi-Ability Benchmarking of Closed-Loop
End-To-End Autonomous Driving", Jia, Yang, Li, Zhang, Yan, "Advances in Neural Information Processing Systems 37", page
819-844, 2024. `api.crossref.org/works/10.52202/085713-1337`: "SAFE: Multitask Failure Detection for
Vision-Language-Action Models", Gu, Ju, Sun, Gilitschenski, Nishimura, Itkina, Shkurti, "Advances in Neural Information
Processing Systems 38", page 44801-44836, 2025. Neither record has a `volume` field. The volume comes from the
container title.

`docs/paper/refs.bib:57` (Bench2Drive) has no volume, pages or DOI. Corrected entry:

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

`docs/paper/refs.bib:296` (SAFE) has `pages = {40041--40076}`, which matches no primary record, and the entry has no DOI.
Corrected entry:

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

Both entries match the mock paper's own entries field for field. `docs/paper/*.tex` contains no "scenario class" or
"CARLA scenario" wording. Its "17 scenario types" (`data.tex:10`, `intro.tex:27`) are Fail2Drive's types, which is
correct, so the Task 2 misattribution does not apply there.

## Task 4: edits and build

| Commit | File | Change |
|---|---|---|
| c1246a9 (saved) | `main.tex` L1608-1611, L1627 | "25 CARLA scenario classes" → "25 scenario classes ... (8 from CARLA's Leaderboard~2.0, 17 added by Fail2Drive)", and "CARLA" dropped at L1626, with source tags |
| abc2404 (saved) | `refs.bib` | peer-reviewed secondary sources recorded on `holm1979simple` (Giacalone 2018), `efron1987better` and `davison1997bootstrap` (Hesterberg 2015) |
| 43b38be | `main.tex` L1607-1611, L1627 | "scenario classes" → "scenario-runner classes"; "which do not match its 17 types one to one"; a tag with Fail2Drive's own "17 new scenario classes", the type-to-class mapping and the Bench2Drive check |
| bde5cf9 | `refs.bib` | Hesterberg quotes marked as the arXiv preprint's (only v1 exists); the TAS text was not read |
| 8f4d71d | `mock-paper-neurips.pdf` | rebuilt from bde5cf9. If the parallel review r21 also rebuilds the PDF, drop this commit and rebuild after merging |

Build (`tectonic -X compile main.tex`): 23 pages (origin/main: 23), 0 undefined references, `main.blg` with 0 warnings,
0 `[?]`, 0 overfull boxes, 5 underfull boxes (origin/main: 5). The body (Section 6, ending with the "Proxy and simulator"
item) ends on page 9. References start on page 9, at non-empty line 39 of 49. Compared page by page with an origin/main
build, only pages 18 and 19 (Appendix G) differ. `check_sealed_imports.py`: "ok: 31 file(s) clean". `check_configs.py`
exits with 0. No Python file was touched, so pytest was not run.

**For review r21 (not citation uses; not edited here, to avoid clashing with r21's edits to `main.tex`):**

1. L344: "at least 295 by 2026-12-11" is true but out of date. `VARIANTS.md:2760` gives "298 + 2 = 300 methods tried,
   reconciled after parallel j113–j114 and j118" (2026-12-12; also commit cf9a2df).
2. L1239 (comment): "details and tags in Appendix E". This comment now sits inside Appendix E, after r20 moved the
   paragraph. The r12 comment at L1241 is out of date for the same reason.
3. L1245: r14 fix 5 (optional), "two sensitivity variants include 0" → "a sensitivity variant and a refit check both
   include 0" (`floor-ratio-ci/report.md:13-14`).

## Still open

- The primary texts of Holm 1979, Efron 1987 (JASA), Davison and Hinkley 1997 and Cochran 1977 are still unread. The
  first three now rest on peer-reviewed secondary sources. Two leads need a browser or a person: DiCiccio and Efron
  1996 (Project Euclid, behind a bot check) and statwww.epfl.ch/davison/BMA (TLS fails here).
- Hesterberg 2015's published wording (TAS) was not read. Only the 2014 arXiv preprint was read.
- `docs/paper/refs.bib:57` and `:296`, with the exact entries above, are for Chris.
- SNF's methods text (closed) and the texts of Hotelling 1936 and Vinod 1976 were not read. Only their metadata was
  checked. This matters only if a paper names these methods.
- Carried over: the wording of `freeze-rule/report.md:20`; the provenance of the replay route list (needs Savio); r13
  item 4 (Gupta's closed loop in Section 2, the owner's decision).

## Commands

```bash
export PATH=/opt/miniconda3/bin:$PATH; D=$TMPDIR/r16dl; UA='cite-check/1.0 (generic)'
git merge --ff-only origin/lw/20261212-093505-13148; git diff origin/main
git diff 1c4e804 origin/main -- docs/mock-paper/neurips/main.tex | grep -v '^ ' | grep -v '^[+-] *%'
git log --oneline --date=iso -- docs/mock-paper/neurips/
grep -n -i 'slonim\|tishby\|similarity network\|canonical correlation\|CCA\|dice' docs/mock-paper/neurips/main.tex
python -I -c "<count \cite uses, keys and bib entries in main.tex/refs.bib>"           # 46 uses, 38 keys, 38 entries
python -I -c "<distinct scenario_of_pair in results/h21/resample-key/resample-key.json>"  # 25 classes
python -I -c "<practice_gaps -> scenario on pilot_slice rows of results/h21/h21b/manifest.json>"  # 17 types, 100 pairs
grep -l "^class $c(" $D/sr/*.py $D/f2d/*.py                                            # per class, cached blobs
python -I -c "<git blob SHA of each cached file vs sr-tree.json (d7bcaf0) and f2d-tree.json (bceb18a)>"  # 0 mismatches
# fetches, one each, curl -A "$UA":
#   https://api.github.com/repos/Thinklab-SJTU/Bench2Drive/git/trees/0.0.4?recursive=1          (55831bf)
#   https://raw.githubusercontent.com/Thinklab-SJTU/Bench2Drive/55831bf.../scenario_runner/srunner/scenarios/
#     {route_obstacles,construction_crash_vehicle,hard_break,opposite_vehicle_taking_priority}.py
#   https://api.crossref.org/works/{10.52202/079017-0025,10.52202/085713-1337,10.1080/00031305.2015.1089789,10.2307/1932409}
#   https://export.arxiv.org/api/query?id_list=1411.5279                                        (v1 only)
#   https://api.openalex.org/works?search=Sampling%20Techniques%20Cochran&filter=publication_year:1977
#   https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pmc&term="finite population correction"... (too broad; not used)
#   https://projecteuclid.org/journals/statistical-science/volume-11/issue-3/.../10.1214/ss/1032280214.full  (Incapsula)
#   https://statwww.epfl.ch/davison/BMA/                                                        (curl exit 60, TLS)
# read from the first worker's same-day cache in $D (fetched 2026-12-12 09:37-09:41): sr/, f2d/, sr-tree.json,
#   f2d-tree.json, bmc-pmc.xml (PMC6054729), hesterberg.txt (arXiv 1411.5279v1), aib.txt and aib-abs.html (NeurIPS 12),
#   snf-pubmed.xml, snftool-{DESCRIPTION,SNF.R,SNF.Rd}, cr-10.1038_nmeth.2810.json, cr-10.1093_biomet_28.3-4.321.json,
#   cr-10.1016_0304-4076_76_90010-5.json, epfl-84830.html
pdftotext -layout docs/source/papers/fail2drive_2604.08535.pdf $TMPDIR/f2d.txt; grep -n -i 'scenario class\|17 \|paired' $TMPDIR/f2d.txt
grep -n -A12 '{jia2024bench2drive\|{safe2025' docs/paper/refs.bib docs/mock-paper/neurips/refs.bib
grep -rn -i 'scenario class\|CARLA scenario\|17 scenario' docs/paper/*.tex docs/mock-paper/neurips/main.tex
cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir $TMPDIR/np-r16 --keep-logs
git archive origin/main docs/mock-paper | tar -x -C $TMPDIR/np-base/src; tectonic -X compile main.tex --outdir $TMPDIR/np-base --keep-logs
grep -c -i undefined main.log; grep -c -i warning main.blg; grep -c -i overfull main.log; grep -c -i underfull main.log
pdfinfo main.pdf; pdftotext -layout main.pdf main.txt; grep -c '\[?\]' main.txt
pdftotext -layout -f 9 -l 9 main.pdf -; for p in 1..23: md5 of each page's text, base vs r16   # pages 18, 19 differ
cp $TMPDIR/np-r16/main.pdf docs/mock-paper/neurips/mock-paper-neurips.pdf
PYTHONPATH=src python scripts/check_sealed_imports.py; PYTHONPATH=src python scripts/check_configs.py
grep -n '= 300\|= 29[5-9]' docs/research/experiments/f2d-dev-simlingo/VARIANTS.md
```
